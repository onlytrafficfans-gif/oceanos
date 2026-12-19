// Slideshow shown while Ocean OS installs.
import QtQuick
import calamares.slideshow 1.0

Presentation {
    id: presentation

    function nextSlide() { presentation.goToNextSlide(); }

    Timer {
        interval: 6000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: nextSlide()
    }

    Slide {
        Rectangle { anchors.fill: parent; color: "#0b1e2a" }
        Image { source: "slide1.png"; anchors.fill: parent; fillMode: Image.PreserveAspectCrop; opacity: 0.7 }
        Text {
            anchors.centerIn: parent; width: parent.width * 0.8
            horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap
            color: "white"; font.pixelSize: 28; font.bold: true
            text: "Welcome to Ocean OS<br/><span style='font-size:18px;font-weight:normal'>The newest kernel, graphics drivers and desktop, every day.</span>"
            textFormat: Text.RichText
        }
    }
    Slide {
        Rectangle { anchors.fill: parent; color: "#0b1e2a" }
        Image { source: "slide2.png"; anchors.fill: parent; fillMode: Image.PreserveAspectCrop; opacity: 0.7 }
        Text {
            anchors.centerIn: parent; width: parent.width * 0.8
            horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap
            color: "white"; font.pixelSize: 28; font.bold: true
            text: "Built for graphics<br/><span style='font-size:18px;font-weight:normal'>Latest Mesa and Vulkan for AMD and Intel, NVIDIA's open driver, Steam, Gamescope and MangoHud ready to go.</span>"
            textFormat: Text.RichText
        }
    }
    Slide {
        Rectangle { anchors.fill: parent; color: "#0b1e2a" }
        Image { source: "slide3.png"; anchors.fill: parent; fillMode: Image.PreserveAspectCrop; opacity: 0.7 }
        Text {
            anchors.centerIn: parent; width: parent.width * 0.8
            horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap
            color: "white"; font.pixelSize: 28; font.bold: true
            text: "Make it yours<br/><span style='font-size:18px;font-weight:normal'>Everything in KDE Plasma can be changed in System Settings. Get apps from Discover.</span>"
            textFormat: Text.RichText
        }
    }

    Slide {
        Rectangle { anchors.fill: parent; color: "#0b1e2a" }
        Image { source: "slide2.png"; anchors.fill: parent; fillMode: Image.PreserveAspectCrop; opacity: 0.7 }
        Text {
            anchors.centerIn: parent; width: parent.width * 0.8
            horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap
            color: "white"; font.pixelSize: 28; font.bold: true
            text: "A full creative studio<br/><span style='font-size:18px;font-weight:normal'>Krita, GIMP, darktable, Blender, Kdenlive, OBS, Ardour, Waveform, MuseScore and more, all installed.</span>"
            textFormat: Text.RichText
        }
    }
    Slide {
        Rectangle { anchors.fill: parent; color: "#0b1e2a" }
        Image { source: "slide1.png"; anchors.fill: parent; fillMode: Image.PreserveAspectCrop; opacity: 0.7 }
        Text {
            anchors.centerIn: parent; width: parent.width * 0.8
            horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap
            color: "white"; font.pixelSize: 28; font.bold: true
            text: "AI built in<br/><span style='font-size:18px;font-weight:normal'>ChatGPT, Claude, Gemini, Grok, Manus and Muse in the AI menu, local models with Ollama, and one-click setup for Claude Code, Codex, Gemini CLI, OpenClaw and Hermes.</span>"
            textFormat: Text.RichText
        }
    }
    function onActivate() { }
    function onLeave() { }
}
