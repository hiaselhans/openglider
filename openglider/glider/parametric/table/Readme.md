# glider tables

## Rib Table

### holes

- HOLE
  1: pos  (Percentage)
  2: size  (Percentage)

- QUERLOCH
  1: pos  (Percentage)
  2: size  (Percentage)

- HOLESQ
  1: x  (Percentage)
  2: width  (Percentage)
  3: height  (Percentage)

- HOLE5
  1: pos  (Percentage)
  2: size  (Percentage)
  3: width  (Percentage)
  4: vertical_shift  (Percentage)
  5: rotation  (Angle)

- HOLESQMULTI
  1: start  (Percentage)
  2: end  (Percentage)
  3: height  (Percentage)
  4: num_holes  (int)
  5: border_width  (Percentage | Length)

- HOLESQMULTI6
  1: start  (Percentage)
  2: end  (Percentage)
  3: height  (Percentage)
  4: num_holes  (int)
  5: border_width  (Percentage | Length)
  6: margin  (Percentage | Length)

- HOLEATP
  1: start  (Percentage)
  2: end  (Percentage)
  3: num_holes  (int)

- HOLEATP5
  1: start  (Percentage)
  2: end  (Percentage)
  3: num_holes  (int)
  4: border  (Length | Percentage)
  5: border_side  (Length | Percentage)

- HOLEATP6
  1: start  (Percentage)
  2: end  (Percentage)
  3: num_holes  (int)
  4: border  (Length | Percentage)
  5: border_side  (Length | Percentage)
  6: corner_size  (Percentage)

- HOLEATP7
  1: start  (Percentage)
  2: end  (Percentage)
  3: num_holes  (int)
  4: border  (Length | Percentage)
  5: border_side  (Length | Percentage)
  6: border_diagonal  (Length | Percentage)
  7: corner_size  (Percentage)

- HOLEATP8
  1: start  (Percentage)
  2: end  (Percentage)
  3: num_holes  (int)
  4: border  (Length | Percentage)
  5: border_side  (Length | Percentage)
  6: border_diagonal  (Length | Percentage)
  7: margin  (Length | Percentage)
  8: corner_size  (Percentage)

- HOLEATP9
  1: start  (Percentage)
  2: end  (Percentage)
  3: num_holes  (int)
  4: border  (Length | Percentage)
  5: border_side  (Length | Percentage)
  6: border_top  (Length | Percentage)
  7: border_diagonal  (Length | Percentage)
  8: margin  (Length | Percentage)
  9: corner_size  (Percentage)

- HOLEATP10
  1: start  (Percentage)
  2: end  (Percentage)
  3: num_holes  (int)
  4: border  (Length | Percentage)
  5: border_side  (Length | Percentage)
  6: border_top  (Length | Percentage)
  7: border_diagonal  (Length | Percentage)
  8: margin  (Length | Percentage)
  9: corner_size  (Percentage)
  10: top_triangle_factor  (Percentage)



### rigidfoils_rib

- RIGIDFOIL
  1: start  (Percentage)
  2: end  (Percentage)
  3: distance  (Length)

- RIGIDFOIL3
  1: start  (Percentage)
  2: end  (Percentage)
  3: distance  (Length)

- RIGIDFOIL5
  1: start  (Percentage)
  2: end  (Percentage)
  3: distance  (Length)
  4: circle_radius  (Length)
  5: circle_amount  (Percentage)

- RIGIDFOIL6
  1: start  (Percentage)
  2: end  (Percentage)
  3: distance  (Length)
  4: circle_radius  (Length)
  5: circle_amount  (Percentage)
  6: inner_allowance  (Length | NoneType)

- RIGIDFOIL8
  1: start  (Percentage)
  2: end  (Percentage)
  3: distance  (Length)
  4: circle_radius  (Length)
  5: circle_amount  (Percentage)
  6: inner_allowance  (Length | NoneType)
  7: material  (str)
  8: diameter  (Length)

- RIGIDFOIL9
  1: start  (Percentage)
  2: end  (Percentage)
  3: distance  (Length)
  4: circle_radius  (Length)
  5: circle_amount  (Percentage)
  6: inner_allowance  (Length | NoneType)
  7: material  (str)
  8: diameter  (Length)
  9: tension  (Percentage)



### material_ribs

- MATERIAL
  * length: 1
  * attributes: Name: str


### rib_modifiers

- SkinRib7
  * length: 12
  * attributes: att_dist: float, height: float, continued_min: bool, continued_min_angle: float, continued_min_delta_y: float, continued_min_end: float, continued_min_x: float, double_first: bool, le_gap: bool, straight_te: bool, te_gap: bool, num_points: int
- XRot
  * length: 1
  * attributes: angle: float
- SkinRib
  1: continued_min_end  (Percentage)
  2: xrot  (Angle)

- SkinRib3
  1: continued_min_end  (Percentage)
  2: xrot  (Angle)
  3: height  (Percentage)

- TrailingEdgeCut
  1: length  (Length | Percentage)

- RibOffset
  1: x  (Length | Percentage)
  2: y  (Length | Percentage)
  3: z  (Length | Percentage)

- RibRotation
  1: x  (Angle | NoneType)
  2: y  (Angle | NoneType)
  3: z  (Angle | NoneType)



### profile_modifiers

- ProfileFactor
  * length: 1
  * attributes: thickness_factor: Any
- ProfileMerge
  * length: 1
  * attributes: merge_factor: Any
- Flap
  * length: 2
  * attributes: begin: Any, amount: Any
- Sharknose
  1: position  (Percentage)
  2: amount  (Percentage)
  3: start  (Percentage)
  4: end  (Percentage)

- Sharknose8
  1: position  (Percentage)
  2: amount  (Percentage)
  3: start  (Percentage)
  4: end  (Percentage)
  5: angle_front  (Percentage)
  6: angle_back  (Percentage)
  7: rigidfoil_circle_radius  (Length)
  8: rigidfoil_circle_amount  (Length)

- SharknoseWithWebbing
  1: position  (Percentage)
  2: amount  (Percentage)
  3: start  (Percentage)
  4: end  (Percentage)
  5: angle_front  (Percentage)
  6: angle_back  (Percentage)
  7: rigidfoil_circle_radius  (Length)
  8: rigidfoil_circle_amount  (Length)
  9: straight_reinforcement_allowance  (Length)

- ProfileModifier
  1: thickness_factor  (float)
  2: merge_factor  (float | NoneType)



### attachment_points_rib

- AHP
  * length: 3
  * attributes: name: str, pos: float, force: Union
- ATP
  1: name  (str)
  2: rib_pos  (Percentage)
  3: force  (float | Vector3D)

- ATP4
  1: name  (str)
  2: rib_pos  (Percentage)
  3: force  (float | Vector3D)
  4: type_name  (str)

- ATPPROTO
  1: name  (str)
  2: rib_pos  (Percentage)
  3: force  (float | Vector3D)
  4: protoloop_distance  (Percentage | Length)

- ATPPROTO5
  1: name  (str)
  2: rib_pos  (Percentage)
  3: force  (float | Vector3D)
  4: protoloop_distance  (Percentage | Length)
  5: protoloops  (int)

- ATPPROTO6
  1: name  (str)
  2: rib_pos  (Percentage)
  3: force  (float | Vector3D)
  4: protoloop_distance  (Percentage | Length)
  5: protoloops  (int)
  6: type_name  (str)

- ATPSingleSkin
  1: name  (str)
  2: rib_pos  (Percentage)
  3: force  (float | Vector3D)
  4: angle_front  (Angle)
  5: angle_back  (Angle)
  6: width  (Length)
  7: height  (Length)



## Cell Table

### cuts

- DESIGNM
  1: x (1)  (Percentage)
  2: x (2)  (Percentage)

- DESIGNO
  1: x (1)  (Percentage)
  2: x (2)  (Percentage)

- orthogonal
  1: x (1)  (Percentage)
  2: x (2)  (Percentage)

- EKV
  1: x (1)  (Percentage)
  2: x (2)  (Percentage)

- EKH
  1: x (1)  (Percentage)
  2: x (2)  (Percentage)

- folded
  1: x (1)  (Percentage)
  2: x (2)  (Percentage)

- CUT3D
  1: x (1)  (Percentage)
  2: x (2)  (Percentage)

- CUT3DSIGMA
  1: x (1)  (Percentage)
  2: x (2)  (Percentage)
  3: sigma  (float)

- cut_3d
  1: x (1)  (Percentage)
  2: x (2)  (Percentage)

- CUT_ROUND
  1: x (1)  (Percentage)
  2: x (2)  (Percentage)
  3: center  (Percentage)
  4: amount  (Length)

- singleskin
  1: x (1)  (Percentage)
  2: x (2)  (Percentage)



### ballooning_modifiers

- BallooningFactor
  * length: 1
  * attributes: amount_factor: Any
- BallooningMerge
  * length: 1
  * attributes: merge_factor: Any
- BallooningRamp
  1: ramp_distance  (Percentage)

- BallooningModifier
  1: ballooning_reference  ('local' | 'cell')
  2: merge_factor  (float | NoneType)
  3: ballooning_factor  (float | NoneType)



### diagonals

- QR
  1: position (1)  (Percentage)
  2: position (2)  (Percentage)
  3: width (1)  (Percentage | Length)
  4: width (2)  (Percentage | Length)
  5: height (1)  (Percentage)
  6: height (2)  (Percentage)

- DIAGONAL
  1: position (1)  (Percentage)
  2: position (2)  (Percentage)
  3: width (1)  (Percentage | Length)
  4: width (2)  (Percentage | Length)
  5: height (1)  (Percentage)
  6: height (2)  (Percentage)
  7: material_code  (str)

- DiagonalWithHoles
  1: position (1)  (Percentage)
  2: position (2)  (Percentage)
  3: width (1)  (Percentage | Length)
  4: width (2)  (Percentage | Length)
  5: height (1)  (Percentage)
  6: height (2)  (Percentage)
  7: material_code  (str)
  8: num_folds  (int)
  9: num_holes  (int)
  10: hole_border_side  (float)
  11: hole_border_front_back  (float)

- FingerDiagonal
  1: lower_position  (Percentage)
  2: lower_width  (Percentage | Length)
  3: upper_start  (Percentage)
  4: upper_end  (Percentage)
  5: fingers  (int)
  6: direction_up  (bool)
  7: material_code  (str)
  8: curve_factor  (Percentage)



### straps

- STRAP
  1: position (1)  (Percentage)
  2: position (2)  (Percentage)
  3: width  (Percentage | Length)

- STRAP3
  1: position (1)  (Percentage)
  2: position (2)  (Percentage)
  3: width  (Percentage | Length)
  4: num_folds  (int)

- STRAP4
  1: position (1)  (Percentage)
  2: position (2)  (Percentage)
  3: width  (Percentage | Length)
  4: num_folds  (int)
  5: material_code  (str)

- VEKTLAENGE
  1: position (1)  (Percentage)
  2: position (2)  (Percentage)

- CurvedStrap
  1: position (1)  (Percentage)
  2: position (2)  (Percentage)
  3: width  (Percentage | Length)
  4: curve_factor  (Percentage)
  5: material_code  (str)



### rigidfoils_cell

- RIGIDFOIL
  * length: 3
  * attributes: x_start: Any, x_end: Any, y: Any
- ENTRYSTRAP
  1: position  (Percentage)
  2: opening_index  (int)
  3: material  (str)
  4: extra_material  (Length)



### material_cells

- MATERIAL
  * length: 1
  * attributes: Name: str


### miniribs

- MINIRIB
  1: y_value  (Percentage)
  2: front_cut  (Percentage)
  3: back_cut  (Percentage)
  4: trailing_edge_cut  (Length)
  5: material_code  (str)

- MINIRIB6
  1: y_value  (Percentage)
  2: front_cut  (Percentage)
  3: back_cut  (Percentage)
  4: trailing_edge_cut  (Length)
  5: material_code  (str)
  6: hole_num  (int)

- MINIRIB8
  1: y_value  (Percentage)
  2: front_cut  (Percentage)
  3: back_cut  (Percentage)
  4: trailing_edge_cut  (Length)
  5: material_code  (str)
  6: hole_num  (int)
  7: split_panel  ('upper' | 'lower' | False | True) - Use upper or lower to split one surface, 1 to split both, or 0 for line marks.
  8: seam_allowance  (Length) - Allowance on the minirib and on both new panel edges when splitting is enabled. Enter a length such as 8mm.



### attachment_points_cell

- ATP
  * length: 4
  * attributes: name: str, cell_pos: float, rib_pos: float, force: Union
- AHP
  * length: 4
  * attributes: name: str, cell_pos: float, rib_pos: float, force: Union
- ATPDIFF
  * length: 5
  * attributes: name: str, cell_pos: float, rib_pos: float, force: Union, offset: float


## General Table

