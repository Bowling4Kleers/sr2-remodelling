def split_edges(me,only=None,angle=.61):
 """Hard edges for the molded plugs: only where the texture is split and the surface turns more than 35 degrees, so the baked detail lines up."""
 import bmesh
 bm=bmesh.new();bm.from_mesh(me);u=bm.loops.layers.uv.active;flat=lambda a,b:(a-b).length<1e-5
 for e in bm.edges:
  if only is not None and not all(q.material_index in only for q in e.link_faces):continue
  if len(e.link_faces)!=2:e.smooth=False;continue
  a,b=e.link_loops;cut=not(flat(a[u].uv,b.link_loop_next[u].uv) and flat(a.link_loop_next[u].uv,b[u].uv));e.smooth=not(cut and e.calc_face_angle(0)>angle)
 bm.to_mesh(me);bm.free()
