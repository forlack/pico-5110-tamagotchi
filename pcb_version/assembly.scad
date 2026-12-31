// Carrier-board version of the tamagotchi. Parts come from case.py and check.py (ref/): run both, then F5.
// After a rebuild: Design > Flush Caches, F5.
/* [View] */
part = "assembly"; // [assembly, exploded, lid_off, mounting, board_only, section, print_plate_1, print_plate_2]
see_through = false;
show_front = true;
show_lid = true;
show_tray_and_battery = true;
show_board = true;
show_plug = false;
// the ESP works with its trimmed pins or without them
esp_pins = true;
// only the board itself: use with part = board_only
bare_board = false;
// pulls everything apart
explode = 0; // [0:0.05:1]
// where the section view cuts, across the width
section_x = 0; // [-21:0.5:21]
/* [Hidden] */
$fn = 40;
module r(n) { import(str("ref/", n, ".stl")); }
module shell(n) { if (see_through) %r(n); else color("Gainsboro") r(n); }
module board() {
  color("Indigo") r("board");                       // OSH Park purple
  color("Gold") { r("pads"); r("screen_pins"); if (esp_pins) r("esp_pins"); }
  color("DarkKhaki") { r("foam"); r("esp_tape"); }
  if (!bare_board) { color("DarkSeaGreen") r("esp"); color("Crimson") r("latch"); color("DimGray") r("board_screw"); }
}
module all(e, front=true, lid=true) {
  if (front) shell("front");
  translate([0,e*6,0]) { color("RoyalBlue") r("tft_board"); color("#222") r("tft_glass"); }
  translate([0,-e*12,0]) color("Silver") { r("button0_nut"); r("button1_nut"); }
  for (i=[0,1]) { color("Silver") { r(str("button",i,"_body")); r(str("button",i,"_washer")); } color("Blue") r(str("button",i,"_cap")); }
  color("Goldenrod") { r("pot"); r("pot_post"); }
  translate([e*14,0,0]) color("Silver") r("pot_nut");
  translate([e*24,0,0]) color("SteelBlue") r("knob");
  color("SkyBlue") translate([0,e*30,0]) r("buzzer");
  color("DimGray") translate([0,-e*12,0]) r("screen_screws");
  if (show_board) translate([0,e*30,0]) board();
  if (show_tray_and_battery) { translate([0,e*48,0]) color("SteelBlue") r("tray"); translate([0,e*62,0]) color("Orange") r("battery"); }
  if (lid) {
    translate([0,e*76,0]) color("SteelBlue") r("plunger");
    translate([0,e*84,0]) color("DarkOrange") r("antenna");
    translate([0,e*98,0]) shell("back");
    translate([0,e*115,0]) color("DimGray") r("case_screws");
  }
  if (show_plug) color("#333") r("usb_plug");
}
if (part == "assembly") all(explode, show_front, show_lid);
else if (part == "exploded") all(1);
else if (part == "lid_off") all(0, true, false);
else if (part == "mounting") {               // red: what keeps the board in place. Blue: the screen it is soldered to
  board(); color("Red") { r("hold"); r("foam"); r("screen_pins"); }
  color("RoyalBlue", 0.5) r("tft_board"); color("SteelBlue") r("plunger"); if (show_lid) %r("back"); if (show_front) %r("front");
}
else if (part == "board_only") board();
else if (part == "section") intersection() { all(0); translate([section_x-100,-50,-60]) cube([100,100,120]); }
else color("SteelBlue") import(str("stl/", part, ".stl"));
