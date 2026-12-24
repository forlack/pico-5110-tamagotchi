// Tamagotchi case viewer. Geometry comes from case.py (stl/) and refs.py (ref/): run both, then F5.
// Bought parts are the models from the original Onshape export, plus envelopes for the battery,
// latch and clipped header pins. Measure yours.

/* [View] */
part = "assembly"; // [assembly, exploded, lid_off, section, print_plate, front, tray, back, plunger, knob]
show_hardware = true;
show_electronics = true;
show_wires = false;
see_through = false;
// where the section view cuts, across the width
section_x = 0; // [-21:0.5:21]

/* [Hidden] */
// mirrored from case.py
Y_FACE = -3; Y_TRAY = 6.1; Y_BACK = 24.9; PL_Y0 = 21.15; KNOB_X0 = 21.5;
$fn = 48;

// printed parts, turned from the bed back into the case
module face_down(y, n) { translate([0,y,0]) rotate([-90,0,0]) import(str("stl/", n, ".stl")); }
module back_down(y, n) { translate([0,y,0]) rotate([90,0,0]) import(str("stl/", n, ".stl")); }
module knob() { translate([KNOB_X0,0,0]) rotate([0,90,0]) import("stl/knob.stl"); }
module ref(n) { import(str("ref/", n, ".stl")); }

module assembly(ex=0, lid=true) {
  if (see_through) %face_down(Y_FACE, "front"); else color("Gainsboro") face_down(Y_FACE, "front");
  translate([0,ex*30,0]) color("SteelBlue") face_down(Y_TRAY, "tray");
  translate([ex*22,0,0]) color("SteelBlue") knob();
  if (lid) {
    translate([0,ex*85,0]) color("Gainsboro") back_down(Y_BACK, "back");
    translate([0,ex*76,0]) color("SteelBlue") face_down(PL_Y0, "plunger");
  }
  if (show_electronics) {
    translate([0,ex*14,0]) {
      color("RoyalBlue") ref("tft_board"); color("#222") ref("tft_glass"); color("Gold") ref("tft_pins");
      for (i=[0,1]) { color("Silver") { ref(str("button",i,"_body")); ref(str("button",i,"_washer")); }
                      color("Blue") ref(str("button",i,"_cap")); }
      color("SkyBlue") ref("buzzer");
      color("Goldenrod") { ref("pot"); ref("pot_post"); }
    }
    translate([0,-ex*12,0]) color("Silver") for (i=[0,1]) ref(str("button",i,"_nut"));
    translate([ex*12,0,0]) color("Silver") ref("pot_nut");
    translate([0,ex*42,0]) color("Orange") ref("battery");
    if (lid) {
      translate([0,ex*62,0]) { color("DarkSeaGreen") ref("xiao"); color("Gold") ref("xiao_pins"); }
      translate([0,ex*66,0]) color("Crimson") ref("latch");
      translate([0,ex*74,0]) color("DarkOrange") ref("antenna");
      if (ex == 0) color("#333") { ref("ant_plug"); ref("ant_cable"); }
    }
  }
  if (show_wires && ex == 0) { color("Magenta") ref("wires"); %ref("slack"); }
  if (show_hardware) color("DimGray") {
    if (lid) { translate([0,ex*105,0]) ref("case_screws"); translate([0,ex*56,0]) ref("stop_screw"); }
    translate([0,-ex*12,0]) ref("tft_screws");
  }
}

if (part == "assembly") assembly();
else if (part == "exploded") assembly(ex=1);
else if (part == "lid_off") assembly(lid=false);
else if (part == "section") intersection() { assembly(); translate([section_x-100,-50,-60]) cube([100,100,120]); }
else if (part == "print_plate") color("SteelBlue") import("stl/print_plate.stl");
else color("SteelBlue") import(str("stl/", part, ".stl"));
