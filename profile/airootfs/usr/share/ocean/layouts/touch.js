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
// Touch: big buttons for touch screens. Full-screen app launcher and a tall dock.
var p = new Panel;
p.location = "bottom"; p.floating = true; p.lengthMode = "fit"; p.alignment = "center";
p.hiding = "none"; p.height = Math.round(gridUnit * 4.4);
var dash = p.addWidget("org.kde.plasma.kickerdash");
dash.currentConfigGroup = ["General"]; dash.writeConfig("icon", "ocean-apps");
pinned(p.addWidget("org.kde.plasma.icontasks"));
p.addWidget("org.ocean.assistant");   // "Chat": click to talk to Claude, ChatGPT or local AI
p.addWidget("org.kde.plasma.systemtray");
p.addWidget("org.kde.plasma.digitalclock");
