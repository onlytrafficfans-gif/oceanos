// Part of Ocean Look. Removes the current panels, then builds this layout.
panels().forEach(function (p) { p.remove(); });
// Ocean Dock: see-through column on the left edge, centered top to bottom,
// with Home, Internet, open apps and Trash; the tilted 3D Apps button alone in
// the bottom-left corner; tray and clock in a small panel top right.
var p = new Panel;
p.location = "left"; p.floating = true; p.lengthMode = "fit"; p.alignment = "center";
p.hiding = "dodgewindows"; p.height = Math.round(gridUnit * 3.4);
var t = p.addWidget("org.kde.plasma.icontasks");
t.currentConfigGroup = ["General"];
t.writeConfig("launchers", [
    "applications:ocean-home.desktop",
    "applications:ocean-internet.desktop"
]);
p.addWidget("org.kde.plasma.trash");   // shows empty/full, drop files on it
var c = new Panel;
c.location = "bottom"; c.floating = true; c.lengthMode = "fit"; c.alignment = "left";
c.height = Math.round(gridUnit * 3.4);
var k = c.addWidget("org.kde.plasma.kickoff");
k.currentConfigGroup = ["General"];
k.writeConfig("icon", "ocean-apps");
var top = new Panel;
top.location = "top"; top.floating = true; top.lengthMode = "fit"; top.alignment = "right";
top.height = Math.round(gridUnit * 1.8);
top.addWidget("org.ocean.assistant");   // "Chat": click to talk to Claude, ChatGPT or local AI
top.addWidget("org.kde.plasma.systemtray");
top.addWidget("org.kde.plasma.digitalclock");
