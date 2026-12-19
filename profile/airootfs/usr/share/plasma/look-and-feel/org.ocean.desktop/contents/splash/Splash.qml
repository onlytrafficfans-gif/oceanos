// Login splash: wallpaper, glowing logo, thin progress bar.
import QtQuick

Image {
    id: root
    source: "images/background.png"
    fillMode: Image.PreserveAspectCrop
    property int stage

    Rectangle { anchors.fill: parent; color: "#0b1e2a"; opacity: 0.55 }

    Image {
        id: logo
        anchors.centerIn: parent
        source: "images/logo.png"
        width: 180; height: 180
        smooth: true
        opacity: 0.0
        NumberAnimation on opacity { to: 1.0; duration: 600; easing.type: Easing.OutCubic }
        SequentialAnimation on scale {
            loops: Animation.Infinite
            NumberAnimation { from: 1.0; to: 1.06; duration: 900; easing.type: Easing.InOutSine }
            NumberAnimation { from: 1.06; to: 1.0; duration: 900; easing.type: Easing.InOutSine }
        }
    }

    Rectangle {
        anchors { top: logo.bottom; topMargin: 48; horizontalCenter: parent.horizontalCenter }
        width: 220; height: 4; radius: 2; color: "#33ffffff"
        Rectangle {
            width: parent.width * Math.min(root.stage / 6, 1); height: parent.height; radius: 2
            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0; color: "#14b8a6" }
                GradientStop { position: 1; color: "#e8c08c" }
            }
            Behavior on width { NumberAnimation { duration: 300; easing.type: Easing.OutCubic } }
        }
    }
}
