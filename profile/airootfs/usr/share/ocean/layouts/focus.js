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

// Focus: thin top bar, full-screen app launcher, dock appears when needed.
var top = new Panel;
top.location = "top"; top.floating = false; top.lengthMode = "fill";
top.hiding = "none"; top.height = Math.round(gridUnit * 1.6);
var dash = top.addWidget("org.kde.plasma.kickerdash");
dash.currentConfigGroup = ["General"]; dash.writeConfig("icon", "ocean-logo");
top.addWidget("org.kde.plasma.panelspacer");
top.addWidget("org.kde.plasma.digitalclock");
top.addWidget("org.kde.plasma.panelspacer");
top.addWidget("org.ocean.assistant");   // "Chat": click to talk to Claude, ChatGPT or local AI
top.addWidget("org.kde.plasma.systemtray");
var dock = new Panel;
dock.location = "bottom"; dock.floating = true; dock.lengthMode = "fit"; dock.alignment = "center";
dock.hiding = "autohide"; dock.height = Math.round(gridUnit * 3);
pinned(dock.addWidget("org.kde.plasma.icontasks"));
