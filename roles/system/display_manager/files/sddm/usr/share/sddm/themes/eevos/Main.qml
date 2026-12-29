import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Item {
    id: root
    width: 1920
    height: 1080

    function cfg(key, fallback) {
        if (typeof config !== "undefined") {
            if (typeof config.keys === "function" && config.keys().indexOf(key) >= 0) {
                return config.stringValue(key)
            }
            if (config[key] !== undefined && config[key] !== "") {
                return config[key]
            }
        }
        return fallback
    }

    readonly property color accent: cfg("accent", "#539f45")
    readonly property color accentAlt: cfg("accentAlt", "#bf40bf")
    readonly property color panelColor: cfg("panel", "#16161e")
    readonly property color textColor: cfg("text", "#f4f7fb")
    readonly property color mutedColor: cfg("muted", "#aeb7c4")
    property string message: ""

    FontLoader {
        id: iosevka
        name: "Iosevka Nerd Font"
    }

    Image {
        id: background
        anchors.fill: parent
        source: cfg("background", "background.jpg")
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
        cache: true
    }

    Rectangle {
        anchors.fill: parent
        color: "#07080d"
        opacity: background.status === Image.Ready ? 0.42 : 1.0
    }

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#05060a" }
            GradientStop { position: 0.48; color: "#00000000" }
            GradientStop { position: 1.0; color: "#05060a" }
        }
        opacity: 0.72
    }

    Rectangle {
        id: topBar
        height: 42
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        color: "#b80c0d12"
        border.color: Qt.rgba(accent.r, accent.g, accent.b, 0.38)
        border.width: 1

        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 24
            anchors.rightMargin: 24
            spacing: 20

            Text {
                text: typeof sddm !== "undefined" ? sddm.hostname : "eevos"
                color: root.textColor
                font.family: iosevka.name
                font.pixelSize: 14
                font.bold: true
                Layout.alignment: Qt.AlignVCenter
            }

            Item { Layout.fillWidth: true }

            Text {
                id: clock
                color: root.textColor
                font.family: iosevka.name
                font.pixelSize: 14
                font.bold: true
                Layout.alignment: Qt.AlignVCenter

                function refresh() {
                    var d = new Date()
                    text = d.toLocaleDateString(Qt.locale(), "dddd dd MMMM") + "  " + d.toLocaleTimeString(Qt.locale(), "HH:mm")
                }

                Component.onCompleted: refresh()
            }
        }
    }

    Timer {
        interval: 1000
        running: true
        repeat: true
        onTriggered: clock.refresh()
    }

    Rectangle {
        id: card
        width: Math.min(420, parent.width - 48)
        anchors.right: parent.right
        anchors.rightMargin: Math.max(32, parent.width * 0.08)
        anchors.verticalCenter: parent.verticalCenter
        radius: 10
        color: Qt.rgba(panelColor.r, panelColor.g, panelColor.b, 0.90)
        border.color: Qt.rgba(accent.r, accent.g, accent.b, 0.52)
        border.width: 1

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 28
            spacing: 14

            Text {
                text: "Welcome"
                color: root.textColor
                font.family: iosevka.name
                font.pixelSize: 28
                font.bold: true
                Layout.fillWidth: true
            }

            Text {
                text: "Sign in to continue"
                color: root.mutedColor
                font.family: iosevka.name
                font.pixelSize: 13
                Layout.fillWidth: true
            }

            TextField {
                id: userField
                Layout.fillWidth: true
                text: typeof userModel !== "undefined" ? userModel.lastUser : ""
                placeholderText: "Username"
                color: root.textColor
                selectedTextColor: root.textColor
                selectionColor: root.accent
                font.family: iosevka.name
                font.pixelSize: 14
                background: Rectangle {
                    implicitHeight: 42
                    radius: 6
                    color: "#b008090e"
                    border.color: userField.activeFocus ? root.accent : "#33ffffff"
                    border.width: 1
                }
                KeyNavigation.tab: passwordField
                onAccepted: passwordField.forceActiveFocus()
            }

            TextField {
                id: passwordField
                Layout.fillWidth: true
                placeholderText: "Password"
                echoMode: TextInput.Password
                color: root.textColor
                selectedTextColor: root.textColor
                selectionColor: root.accent
                font.family: iosevka.name
                font.pixelSize: 14
                background: Rectangle {
                    implicitHeight: 42
                    radius: 6
                    color: "#b008090e"
                    border.color: passwordField.activeFocus ? root.accent : "#33ffffff"
                    border.width: 1
                }
                KeyNavigation.tab: sessionBox
                onAccepted: loginButton.clicked()
            }

            ComboBox {
                id: sessionBox
                Layout.fillWidth: true
                model: typeof sessionModel !== "undefined" ? sessionModel : null
                textRole: "name"
                currentIndex: typeof sessionModel !== "undefined" ? sessionModel.lastIndex : -1
                font.family: iosevka.name
                font.pixelSize: 13
                background: Rectangle {
                    implicitHeight: 38
                    radius: 6
                    color: "#99161722"
                    border.color: sessionBox.activeFocus ? root.accent : "#26ffffff"
                    border.width: 1
                }
                contentItem: Text {
                    text: sessionBox.displayText
                    color: root.textColor
                    verticalAlignment: Text.AlignVCenter
                    leftPadding: 12
                    rightPadding: 30
                    font: sessionBox.font
                    elide: Text.ElideRight
                }
            }

            Text {
                id: errorText
                text: root.message
                visible: text.length > 0
                color: root.accentAlt
                font.family: iosevka.name
                font.pixelSize: 12
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
            }

            Button {
                id: loginButton
                Layout.fillWidth: true
                text: "Log in"
                font.family: iosevka.name
                font.pixelSize: 14
                font.bold: true
                onClicked: {
                    root.message = ""
                    sddm.login(userField.text, passwordField.text, sessionBox.currentIndex)
                }
                background: Rectangle {
                    implicitHeight: 42
                    radius: 6
                    color: loginButton.down ? Qt.darker(root.accent, 1.25) : root.accent
                    border.color: "#66ffffff"
                    border.width: loginButton.activeFocus ? 1 : 0
                }
                contentItem: Text {
                    text: loginButton.text
                    color: "white"
                    font: loginButton.font
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 8

                Button {
                    text: "Suspend"
                    visible: typeof sddm !== "undefined" && sddm.canSuspend
                    Layout.fillWidth: true
                    onClicked: sddm.suspend()
                    background: Rectangle { radius: 6; color: "#33161722"; border.color: "#26ffffff" }
                    contentItem: Text { text: parent.text; color: root.mutedColor; font.family: iosevka.name; font.pixelSize: 12; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                }

                Button {
                    text: "Reboot"
                    visible: typeof sddm !== "undefined" && sddm.canReboot
                    Layout.fillWidth: true
                    onClicked: sddm.reboot()
                    background: Rectangle { radius: 6; color: "#33161722"; border.color: "#26ffffff" }
                    contentItem: Text { text: parent.text; color: root.mutedColor; font.family: iosevka.name; font.pixelSize: 12; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                }

                Button {
                    text: "Power"
                    visible: typeof sddm !== "undefined" && sddm.canPowerOff
                    Layout.fillWidth: true
                    onClicked: sddm.powerOff()
                    background: Rectangle { radius: 6; color: "#33161722"; border.color: "#26ffffff" }
                    contentItem: Text { text: parent.text; color: root.mutedColor; font.family: iosevka.name; font.pixelSize: 12; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                }
            }
        }
    }

    Connections {
        target: typeof sddm !== "undefined" ? sddm : null
        function onLoginFailed() {
            passwordField.text = ""
            passwordField.forceActiveFocus()
            root.message = "Authentication failed"
        }
    }

    Component.onCompleted: passwordField.forceActiveFocus()
}
