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

// Modern: full-width bottom bar, start menu and apps in the middle.
var p = new Panel;
p.location = "bottom"; p.floating = false; p.lengthMode = "fill";
p.hiding = "none"; p.height = Math.round(gridUnit * 2.4);
p.addWidget("org.kde.plasma.panelspacer");
menu(p);
pinned(p.addWidget("org.kde.plasma.icontasks"));
p.addWidget("org.kde.plasma.panelspacer");
p.addWidget("org.ocean.assistant");   // "Chat": click to talk to Claude, ChatGPT or local AI
p.addWidget("org.kde.plasma.systemtray");
var c = p.addWidget("org.kde.plasma.digitalclock");
c.currentConfigGroup = ["Appearance"]; c.writeConfig("showDate", "true");
p.addWidget("org.kde.plasma.showdesktop");
