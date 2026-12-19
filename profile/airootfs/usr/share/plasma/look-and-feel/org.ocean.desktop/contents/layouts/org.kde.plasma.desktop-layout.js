// Ocean default desktop.
var wallpaper = "/usr/share/wallpapers/Ocean/";

// Clean desktop: no desktop icons. A see-through column on the left edge,
// centered top to bottom: Home, Internet, the apps open right now, and Trash.
// The tilted 3D "Apps" button sits on its own in the bottom-left corner,
// like the Windows Start button. Tray and clock sit top right.
var panel = new Panel;
panel.location = "left";        // a column on the left edge
panel.height = Math.round(gridUnit * 3.4);   // the column's width
panel.floating = true;
panel.lengthMode = "fit";        // shrink to its contents, like a dock
panel.alignment = "center";     // vertically centered on the left edge
panel.hiding = "dodgewindows";   // gets out of the way of maximised windows

var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:ocean-home.desktop",
    "applications:ocean-internet.desktop"
]);
panel.addWidget("org.kde.plasma.trash");   // shows empty/full, drop files on it

var corner = new Panel;
corner.location = "bottom";
corner.height = Math.round(gridUnit * 3.4);
corner.floating = true;
corner.lengthMode = "fit";
corner.alignment = "left";      // Apps button in the bottom-left corner
var kickoff = corner.addWidget("org.kde.plasma.kickoff");
kickoff.currentConfigGroup = ["General"];
kickoff.writeConfig("icon", "ocean-apps");

var top = new Panel;
top.location = "top";
top.floating = true;
top.lengthMode = "fit";
top.alignment = "right";
top.height = Math.round(gridUnit * 1.8);
top.addWidget("org.ocean.assistant");   // "Chat": click to talk to Claude, ChatGPT or local AI
top.addWidget("org.kde.plasma.systemtray");
var clock = top.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", "false");

// Wallpaper on every screen
var allDesktops = desktops();
for (var i = 0; i < allDesktops.length; i++) {
    var d = allDesktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", wallpaper);
}

