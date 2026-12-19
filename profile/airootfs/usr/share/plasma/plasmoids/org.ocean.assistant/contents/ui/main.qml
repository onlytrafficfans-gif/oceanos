// "Chat": a button in the top bar, left of the tray icons. Clicking it opens
// the Ocean AI chat. Answers come from Claude, ChatGPT
// or local Ollama through /usr/lib/ocean/ocean-ai-ask, which runs as the user.
// The AI only gets the text typed here; it cannot run commands.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as P5Support

PlasmoidItem {
    id: root
    Plasmoid.icon: "ocean-ai-chat"
    toolTipMainText: "Chat"
    toolTipSubText: "Ask Claude, ChatGPT or local AI"
    // In a panel: the "Chat" button below. Dropped on the desktop: the chat box itself.
    preferredRepresentation: Plasmoid.formFactor === PlasmaCore.Types.Planar ? fullRepresentation : compactRepresentation
    onExpandedChanged: if (expanded) Qt.callLater(() => { if (root.inputField) root.inputField.forceActiveFocus() })
    property var inputField: null

    compactRepresentation: MouseArea {
        Layout.minimumWidth: row.implicitWidth + Kirigami.Units.largeSpacing * 2
        Layout.preferredWidth: Layout.minimumWidth
        hoverEnabled: true
        onClicked: root.expanded = !root.expanded
        Accessible.name: "Chat"
        Accessible.role: Accessible.Button
        Rectangle {
            anchors.fill: parent
            anchors.margins: Kirigami.Units.smallSpacing / 2
            radius: height / 2
            color: root.expanded ? "#d1a64c" : parent.containsMouse ? Qt.rgba(1, 1, 1, 0.15) : Qt.rgba(0, 0, 0, 0.28)
        }
        RowLayout {
            id: row
            anchors.centerIn: parent
            spacing: Kirigami.Units.smallSpacing
            Kirigami.Icon {
                source: "ocean-ai-chat"
                color: root.expanded ? "#111111" : "#ffffff"
                isMask: true
                Layout.preferredWidth: Kirigami.Units.iconSizes.small
                Layout.preferredHeight: Layout.preferredWidth
            }
            PC3.Label { text: "Chat"; font.bold: true; color: root.expanded ? "#111111" : "#ffffff" }
        }
    }

    readonly property var providers: [
        {id: "claude", name: "Claude", icon: "ocean-ai-claude"},
        {id: "chatgpt", name: "ChatGPT", icon: "ocean-ai-chatgpt"},
        {id: "local", name: "Local", icon: "ocean-ai-local"}
    ]
    readonly property string helper: "/usr/lib/ocean/ocean-ai-ask"
    readonly property int maxArg: 100000
    property bool busy: false
    property string pending: ""

    ListModel { id: chat }   // role: "user" | "assistant" | "note", text

    P5Support.DataSource {
        id: exec
        engine: "executable"
        connectedSources: []
        onNewData: (source, data) => {
            disconnectSource(source)
            if (source !== root.pending) return
            root.pending = ""
            root.busy = false
            chat.remove(chat.count - 1)            // the "Thinking…" bubble
            let reply
            try { reply = JSON.parse(data["stdout"]) } catch (e) { reply = null }
            if (reply && reply.ok) {
                chat.append({role: "assistant", text: reply.text})
            } else {
                const why = reply && reply.error ? reply.error
                          : "Ocean AI could not answer (" + (data["stderr"] || "no reply") + ")."
                chat.append({role: "note", text: why})
                // the question stays visible but is not sent again as history
                for (let i = chat.count - 2; i >= 0; i--) {
                    if (chat.get(i).role === "user") { chat.setProperty(i, "role", "asked"); break }
                }
            }
            list.positionViewAtEnd()
        }
    }

    function encode(msgs) {
        return Qt.btoa(encodeURIComponent(JSON.stringify({provider: Plasmoid.configuration.provider, messages: msgs})))
    }

    function ask(text) {
        text = text.trim()
        if (!text || busy) return
        chat.append({role: "user", text: text})
        let msgs = []
        for (let i = 0; i < chat.count; i++) {
            const m = chat.get(i)
            if (m.role === "user" || m.role === "assistant") msgs.push({role: m.role, content: m.text})
        }
        let arg = encode(msgs)
        while (arg.length > maxArg && msgs.length > 1) { msgs.shift(); arg = encode(msgs) }
        if (arg.length > maxArg) {
            chat.setProperty(chat.count - 1, "role", "asked")
            chat.append({role: "note", text: "That message is too long. Try a shorter one."})
            return
        }
        busy = true
        chat.append({role: "note", text: "Thinking…"})
        pending = helper + " " + arg        // base64 only: safe for the shell
        exec.connectSource(pending)
        input.text = ""
        list.positionViewAtEnd()
    }

    function settings() { exec.connectSource("ocean-ai-settings") }

    fullRepresentation: ColumnLayout {
        Layout.preferredWidth: Kirigami.Units.gridUnit * 24
        Layout.preferredHeight: Kirigami.Units.gridUnit * 18
        Layout.minimumWidth: Kirigami.Units.gridUnit * 18
        spacing: Kirigami.Units.smallSpacing * 2

        RowLayout {
            Layout.fillWidth: true
            Kirigami.Icon { source: "ocean-logo"; Layout.preferredWidth: Kirigami.Units.iconSizes.medium; Layout.preferredHeight: width }
            PC3.Label { text: "Chat"; font.bold: true; font.pointSize: Kirigami.Theme.defaultFont.pointSize * 1.2; Layout.fillWidth: true }
            Repeater {
                model: root.providers
                PC3.ToolButton {
                    required property var modelData
                    text: modelData.name
                    icon.name: modelData.icon
                    checkable: true
                    checked: Plasmoid.configuration.provider === modelData.id
                    onClicked: Plasmoid.configuration.provider = modelData.id
                    PC3.ToolTip.text: "Answers come from " + modelData.name
                    PC3.ToolTip.visible: hovered
                }
            }
            PC3.ToolButton { icon.name: "configure"; onClicked: root.settings(); PC3.ToolTip.text: "Ocean AI settings: keys and models"; PC3.ToolTip.visible: hovered }
            PC3.ToolButton { icon.name: "edit-clear-history"; enabled: chat.count > 0 && !root.busy; onClicked: chat.clear(); PC3.ToolTip.text: "New chat"; PC3.ToolTip.visible: hovered }
        }

        ListView {
            id: list
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: chat.count > 0
            clip: true
            spacing: Kirigami.Units.smallSpacing * 2
            model: chat
            QQC2.ScrollBar.vertical: PC3.ScrollBar {}
            delegate: Item {
                required property string role
                required property string text
                width: ListView.view.width
                height: bubble.height
                Rectangle {
                    id: bubble
                    readonly property bool mine: role === "user" || role === "asked"
                    anchors.right: mine ? parent.right : undefined
                    anchors.horizontalCenter: role === "note" ? parent.horizontalCenter : undefined
                    width: Math.min(body.implicitWidth + Kirigami.Units.largeSpacing * 2, parent.width * (role === "note" ? 1 : 0.86))
                    height: body.implicitHeight + Kirigami.Units.largeSpacing
                    radius: Kirigami.Units.cornerRadius * 2
                    color: mine ? "#d1a64c" : role === "note" ? "transparent" : Qt.rgba(0.5, 0.5, 0.5, 0.18)
                    TextEdit {
                        id: body
                        anchors.centerIn: parent
                        width: Math.min(implicitWidth, parent.parent.width * 0.86 - Kirigami.Units.largeSpacing * 2)
                        text: parent.parent.text
                        readOnly: true
                        selectByMouse: true
                        wrapMode: Text.Wrap
                        textFormat: TextEdit.PlainText
                        color: bubble.mine ? "#17120a" : role === "note" ? Kirigami.Theme.disabledTextColor : Kirigami.Theme.textColor
                        horizontalAlignment: role === "note" ? Text.AlignHCenter : Text.AlignLeft
                    }
                }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            PC3.TextField {
                id: input
                Layout.fillWidth: true
                placeholderText: "Ask anything…"
                Component.onCompleted: root.inputField = input
                enabled: !root.busy
                onAccepted: root.ask(text)
            }
            PC3.Button { icon.name: "go-next"; enabled: !root.busy && input.text.trim().length > 0; onClicked: root.ask(input.text); PC3.ToolTip.text: "Send"; PC3.ToolTip.visible: hovered }
        }

        Flow {
            Layout.fillWidth: true
            visible: chat.count === 0
            spacing: Kirigami.Units.smallSpacing
            Repeater {
                model: ["Plan my day", "Write a caption for a beach photo", "Which app edits video?", "Explain Linux in one minute"]
                PC3.Button { required property string modelData; text: modelData; flat: true; onClicked: root.ask(modelData) }
            }
        }
        Item { Layout.fillHeight: true; visible: chat.count === 0 }
    }
}
