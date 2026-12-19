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
// Sidebar: like Ubuntu. A full-height dock on the left with the app grid at the
// bottom, plus a thin top bar with the clock in the middle.
var top = new Panel;
top.location = "top"; top.floating = false; top.lengthMode = "fill";
top.hiding = "none"; top.height = Math.round(gridUnit * 1.6);
top.addWidget("org.kde.plasma.panelspacer");
top.addWidget("org.kde.plasma.digitalclock");
top.addWidget("org.kde.plasma.panelspacer");
top.addWidget("org.ocean.assistant");   // "Chat": click to talk to Claude, ChatGPT or local AI
top.addWidget("org.kde.plasma.systemtray");
var side = new Panel;
side.location = "left"; side.floating = false; side.lengthMode = "fill";
side.hiding = "none"; side.height = Math.round(gridUnit * 3.0);
pinned(side.addWidget("org.kde.plasma.icontasks"));
side.addWidget("org.kde.plasma.panelspacer");
var dash = side.addWidget("org.kde.plasma.kickerdash");
dash.currentConfigGroup = ["General"]; dash.writeConfig("icon", "ocean-apps");
