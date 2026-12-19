// Ocean default desktop.
var wallpaper = "/usr/share/wallpapers/Ocean/";

// Clean desktop: no desktop icons. One see-through dock standing up on the left edge, centered top to bottom,
// holding a
// single tilted 3D "Apps" button (like the Windows Start button), Home,
// Internet, the apps that are open right now, and Trash. Tray and clock sit top right.
var panel = new Panel;
panel.location = "left";        // a column on the left edge
panel.height = Math.round(gridUnit * 3.4);   // the column's width
panel.floating = true;
panel.lengthMode = "fit";        // shrink to its contents, like a dock
panel.alignment = "center";     // vertically centered on the left edge
panel.hiding = "dodgewindows";   // gets out of the way of maximised windows

var kickoff = panel.addWidget("org.kde.plasma.kickoff");
kickoff.currentConfigGroup = ["General"];
kickoff.writeConfig("icon", "ocean-apps");

var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:ocean-home.desktop",
    "applications:ocean-internet.desktop"
]);
panel.addWidget("org.kde.plasma.trash");   // shows empty/full, drop files on it

var top = new Panel;
top.location = "top";
top.floating = true;
top.lengthMode = "fit";
top.alignment = "right";
top.height = Math.round(gridUnit * 1.8);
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
