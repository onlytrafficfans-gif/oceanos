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
// Shelf: like ChromeOS. Launcher at the far left, pinned apps in the middle,
// tray and clock at the right, on a full-width bottom shelf.
var p = new Panel;
p.location = "bottom"; p.floating = false; p.lengthMode = "fill";
p.hiding = "none"; p.height = Math.round(gridUnit * 2.6);
var dash = p.addWidget("org.kde.plasma.kickerdash");
dash.currentConfigGroup = ["General"]; dash.writeConfig("icon", "ocean-apps");
p.addWidget("org.kde.plasma.panelspacer");
pinned(p.addWidget("org.kde.plasma.icontasks"));
p.addWidget("org.kde.plasma.panelspacer");
p.addWidget("org.ocean.assistant");   // "Chat": click to talk to Claude, ChatGPT or local AI
p.addWidget("org.kde.plasma.systemtray");
var c = p.addWidget("org.kde.plasma.digitalclock");
c.currentConfigGroup = ["Appearance"]; c.writeConfig("showDate", "false");
