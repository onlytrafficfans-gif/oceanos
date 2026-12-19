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
        "applications:firefox.desktop",
        "applications:org.kde.konsole.desktop",
        "applications:org.kde.discover.desktop",
        "applications:systemsettings.desktop"
    ]);
    return widget;
}

// Ocean Dock: one floating, centered dock at the bottom.
var p = new Panel;
p.location = "bottom"; p.floating = true; p.lengthMode = "fit"; p.alignment = "center";
p.hiding = "dodgewindows"; p.height = Math.round(gridUnit * 2.6);
menu(p);
p.addWidget("org.kde.plasma.marginsseparator");
pinned(p.addWidget("org.kde.plasma.icontasks"));
p.addWidget("org.kde.plasma.marginsseparator");
p.addWidget("org.kde.plasma.systemtray");
p.addWidget("org.kde.plasma.digitalclock");
