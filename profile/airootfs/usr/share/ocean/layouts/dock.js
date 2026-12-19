// Part of Ocean Look. Removes the current panels, then builds this layout.
panels().forEach(function (p) { p.remove(); });
// Ocean Dock: the tilted 3D Apps button plus open apps on a see-through dock in the bottom-left corner,
// nothing pinned; tray and clock in a small panel top right.
var p = new Panel;
p.location = "bottom"; p.floating = true; p.lengthMode = "fit"; p.alignment = "left";
p.hiding = "dodgewindows"; p.height = Math.round(gridUnit * 3.4);
var k = p.addWidget("org.kde.plasma.kickoff");
k.currentConfigGroup = ["General"];
k.writeConfig("icon", "ocean-apps");
var t = p.addWidget("org.kde.plasma.icontasks");
t.currentConfigGroup = ["General"];
t.writeConfig("launchers", []);
var top = new Panel;
top.location = "top"; top.floating = true; top.lengthMode = "fit"; top.alignment = "right";
top.height = Math.round(gridUnit * 1.8);
top.addWidget("org.kde.plasma.systemtray");
top.addWidget("org.kde.plasma.digitalclock");
