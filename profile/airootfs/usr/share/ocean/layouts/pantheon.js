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
// Pantheon: like elementary OS. A slim top bar with the clock centered, and a
// small centered dock at the bottom.
var top = new Panel;
top.location = "top"; top.floating = false; top.lengthMode = "fill";
top.hiding = "none"; top.height = Math.round(gridUnit * 1.5);
menu(top);
top.addWidget("org.kde.plasma.panelspacer");
top.addWidget("org.kde.plasma.digitalclock");
top.addWidget("org.kde.plasma.panelspacer");
top.addWidget("org.ocean.assistant");   // "Chat": click to talk to Claude, ChatGPT or local AI
top.addWidget("org.kde.plasma.systemtray");
var dock = new Panel;
dock.location = "bottom"; dock.floating = true; dock.lengthMode = "fit"; dock.alignment = "center";
dock.hiding = "dodgewindows"; dock.height = Math.round(gridUnit * 2.8);
pinned(dock.addWidget("org.kde.plasma.icontasks"));
