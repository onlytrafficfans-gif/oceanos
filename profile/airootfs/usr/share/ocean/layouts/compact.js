// Part of Ocean Look. Removes the current panels, then builds this layout.
panels().forEach(function (p) { p.remove(); });
function menu(panel) {
    var k = panel.addWidget("org.kde.plasma.kickoff");
    k.currentConfigGroup = ["General"];
    k.writeConfig("icon", "ocean-logo");
    return k;
}
function pinned(widget) {
    widget.currentConfigGroup = ["General"];
    widget.writeConfig("launchers", [
        "applications:org.kde.dolphin.desktop",
        "applications:ocean-internet.desktop",
        "applications:org.kde.konsole.desktop",
        "applications:org.kde.discover.desktop",
        "applications:systemsettings.desktop"
    ]);
    return widget;
}
// Compact: one thin full-width bar at the bottom with small icons, for small screens.
var p = new Panel;
p.location = "bottom"; p.floating = false; p.lengthMode = "fill";
p.hiding = "none"; p.height = Math.round(gridUnit * 1.6);
menu(p);
pinned(p.addWidget("org.kde.plasma.icontasks"));
p.addWidget("org.kde.plasma.panelspacer");
p.addWidget("org.ocean.assistant");   // "Chat": click to talk to Claude, ChatGPT or local AI
p.addWidget("org.kde.plasma.systemtray");
p.addWidget("org.kde.plasma.digitalclock");
