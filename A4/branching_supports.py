# Generate Supports 
#! python 3
# Inputs:  surface, panel_vertices (list), roots (list), uv_point, ground_z, length, angle, max_depth, seed
# Outputs: support_curves (tree {main branch; depth}), contact_points

import math
import random
import System
import Rhino.Geometry as rg
import rhinoscriptsyntax as rs
from Grasshopper import DataTree                # Making so that data trees can be made, mainly to seperata each depth 
from Grasshopper.Kernel.Data import GH_Path     # Used to assign the supprt "lines" into wanted sloths

TOL = 0.01                                      # contact tolerance in model units
LENGTH_SCALE = 0.75                             # each level is shorter than its parent


def pierces_roof(line):                                                         #check if support intersects with the roof surfaec
    events = rg.Intersect.Intersection.CurveSurface(line, surface, TOL, TOL)    
    return any(rs.Distance(e.PointA, line.PointAtEnd) > TOL for e in events)


def add_curve(line, group, depth):
    support_curves.Add(line, GH_Path(group, depth))                             # sorting the lines onto the data tree

class Branch:
    """A branch agent: it knows its state and decides to split, attach or be pruned."""

    def __init__(self, start, targets, length, depth, group):                   # Starting a branch
        self.start = start
        self.targets = targets
        self.length = length
        self.depth = depth
        self.group = group


    def rise(self):                                                             # height from start to lowest the point
        return min(p.Z for p in self.targets) - self.start.Z


    def should_attach(self):
        return len(self.targets) == 1 or self.depth >= max_depth or self.rise() <= TOL      # Stopping rule, if 1 target left or if max depth is reached


    def next_tip(self):                                                                      #Tilt angle from vertical toward the centre of the targets
        cx = sum(p.X for p in self.targets) / len(self.targets)
        cy = sum(p.Y for p in self.targets) / len(self.targets)
        horizontal = rg.Vector3d(cx - self.start.X, cy - self.start.Y, 0)           # horizontal vector
        horizontal.Unitize()                                                        # vector = 1 unitized
        a = math.radians(angle + rng.uniform(-5, 5))                                # angle +-5deg random to radians
        direction = horizontal * math.sin(a) + rg.Vector3d.ZAxis * math.cos(a)      # the Directional Vector

        step = self.length * rng.uniform(0.9, 1.1)                                      # randomizing length with +-10%
        step = min(step, 0.6 * min(rs.Distance(self.start, p) for p in self.targets))   # max 60% towards target horizontal
        if direction.Z > TOL:
            step = min(step, 0.7 * self.rise() / direction.Z)                           # max 70% towards target vertically
        return self.start + direction * step                                        # new endpoint


    def children(self, tip):                                                                     #Split the targets in two halves along their widest direction
        spread_x = max(p.X for p in self.targets) - min(p.X for p in self.targets)          # space in x direction
        spread_y = max(p.Y for p in self.targets) - min(p.Y for p in self.targets)          # space in y direction
        if spread_x >= spread_y:                                                            
            ordered = sorted(self.targets, key=lambda p: (p.X, p.Y))                        
        else:
            ordered = sorted(self.targets, key=lambda p: (p.Y, p.X))                        # sort after biggest value
        half = len(ordered) // 2                                                            # half the length as integer
        return [Branch(tip, part, self.length * LENGTH_SCALE, self.depth + 1, self.group)
                for part in (ordered[:half], ordered[half:])]                               # constructing baby branches with each half length

    def attach(self):                                                                           #Terminal branches: keep verified contacts, prune misses
        attached = False
        for target in self.targets:
            line = rg.LineCurve(self.start, target)
            ok, u, v = surface.ClosestPoint(line.PointAtEnd)
            gap = rs.Distance(line.PointAtEnd, surface.PointAt(u, v)) if ok else float("inf")
            if gap <= TOL and not pierces_roof(line):                                           
                add_curve(line, self.group, self.depth)
                contact_points.append(line.PointAtEnd)
                gaps.append(gap)                                        # If line goes to surface without peircing, assign the attachpoints and store length
                attached = True
            else:
                missed.append(target)                                   # Otherwise it missed 
        return attached                                                     

    def grow(self):                                                     #Recursive step. Returns True if this branch leads to a contact
        if self.should_attach():
            return self.attach()                                        
        tip = self.next_tip()                                           # locate new endpoint
        line = rg.LineCurve(self.start, tip)                            # make branch
        if pierces_roof(line):                                          
            return self.attach()                                        # if hit surface, just make previous attackment directly
        results = [child.grow() for child in self.children(tip)]        
        if any(results):
            add_curve(line, self.group, self.depth)                      # if just one hit, keep support
            return True
        return False                                                     # no child branch reached the roof: terminate the branch


def nearest_index(point, indices):                                                  
    return min(indices, key=lambda i: rs.Distance(panel_vertices[i], point))    


def target_groups():
    """One group per root. A panel vertex can only be claimed once."""
    assert len(roots) <= len(panel_vertices), "More roots than panel vertices"
    free = set(range(len(panel_vertices)))
    groups = []
    for r in roots:
        i = nearest_index(r, free)
        free.remove(i)
        groups.append([i])
    for _ in range(2 ** (max_depth - 1) - 1):
        for group in groups:
            if free:
                i = nearest_index(panel_vertices[group[0]], free)
                free.remove(i)
                group.append(i)
    return [[panel_vertices[i] for i in group] for group in groups]


# get input from grasshopper, rhino or other geometries - simple messages to alarm if invalid input
assert surface is not None, "Connect a surface"
assert panel_vertices, "Connect panel_vertices"
assert roots, "Connect roots"
assert length > 0, "length must be positive"
assert 1 <= max_depth <= 6, "Use max_depth from 1 to 6"             #making sure that recussion doesnt get to coatic, (4 is nice, visually)
if isinstance(surface, rg.Brep):
    surface = surface.Faces[0]

rng = random.Random(int(seed))                                      # preperations for random, datatree and branch information
support_curves = DataTree[System.Object]()
contact_points, gaps, missed = [], [], []

top = surface.PointAt(surface.Domain(0).ParameterAt(uv_point.X),    # Finding the foot for support   
                      surface.Domain(1).ParameterAt(uv_point.Y))    # fund with u,v on parametized surface
base = rg.Point3d(top.X, top.Y, ground_z)                           # finding identical points just projected on the ground z=0
height = top.Z - ground_z                                           # distance from ground to surface
assert height > 0                                                   # making sure that roof is above ground level
fork = base + rg.Vector3d.ZAxis * min(length, 0.5 * height)         # limiting the base branch to not exceed half the hight

results = []
for number, targets in enumerate(target_groups(), start=1):         
    agent = Branch(fork, targets, length * LENGTH_SCALE, 1, number)
    attached = agent.grow()
    results.append(attached)
    print(f"Branch {number}: {len(targets)} targets, attached = {attached}")

if any(results):                                                # if any branch made the roof surface then store in datatree
    add_curve(rg.LineCurve(base, fork), 0, 0)  

print(f"Contacts: {len(contact_points)} | Pruned tips: {len(missed)}")      
if gaps:
    print(f"Largest contact gap: {max(gaps):.6f} (tolerance {TOL})")        # print gap if any errors when attaching