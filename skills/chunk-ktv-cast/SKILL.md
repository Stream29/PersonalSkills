---
name: chunk-ktv-cast
description: Cast Linux PC screen and audio to a 纯K (ChunK KTV) room screen via an Android phone USB ADB relay.
---

# ChunK KTV Cast

```kotlin
@file:Import("~/.agents/skills/redmi-k90-max/SKILL.md")

fun castToChunK(room: String) {
    // Phone must already be on ChunK Wi-Fi and paired via WeChat QR (conn.dolphinstar.cn).
    // Do not modify the PC's Mihomo/TUN routing; it hijacks cross-subnet private IPs (e.g. 192.168.254.x).
    val renderer = withContext(RedmiK90Max + Sudo) {
        // Sniff SSDP NOTIFY on phone wlan0 (port 1900, Access-Control-Allow-Origin: http://conn.dolphinstar.cn);
        // PC-side LAN scans miss cross-subnet renderers and surface decoys (e.g. 我的阿里云TV+, 192.168.8.168).
        val candidates = `Capture SSDP NOTIFY locations from conn.dolphinstar.cn on phone wlan0`()
        // Never cast without fetching /description.xml and matching <friendlyName> to the exact room (e.g. 纯K-A27).
        candidates.singleOrNull { `Fetch /description.xml and match <friendlyName>`(it, room) }
            ?: error("No exact <friendlyName> match for $room; abort to avoid casting to another room")
    }

    // Use distinct phone ports for listener (0.0.0.0:streamPort) and adb reverse (127.0.0.1:usbPort)
    // to avoid "Address already in use".
    val relay = `Cross-compile static linux/arm64 Go TCP relay to phone /data/local/tmp`(
        streamListen = "0.0.0.0:18080 -> 127.0.0.1:18081",
        controlListen = "127.0.0.1:14952 -> ${renderer.ip}:${renderer.port}",
    )
    `Bind USB tunnels: adb reverse tcp:18081 tcp:18080 and adb forward tcp:14952 tcp:14952`()
    check(`Fetch http://127.0.0.1:14952/description.xml and re-verify <friendlyName>`(room))

    // Capture GNOME Wayland monitor (org.gnome.Mutter.ScreenCast, cursor-mode=1) via pipewiresrc
    // with keepalive-time=100 + videorate so static desktops keep steady 30fps.
    // Mix default sink .monitor (pulsesrc) with silent audiotestsrc via audiomixer so suspended sinks never stall.
    // Prioritize image quality and A/V sync over latency (DLNA buffer delay is acceptable);
    // do not drop to low-bitrate ultrafast/baseline FLV.
    // Launch detached (start_new_session + closed stdio) so chat interruptions do not kill the live stream.
    val streamUrl = "http://${RedmiK90Max.wlanIp}:18080/live.ts"
    `Start detached local HTTP video/MP2T server on 127.0.0.1:18080`(
        video = "1920x1080@30, x264enc tune=zerolatency speed-preset=veryfast bitrate=5000 key-int-max=30 bframes=0, profile=main, h264parse config-interval=1",
        audio = "48kHz stereo, avenc_aac bitrate=128000",
        mux = "mpegtsmux alignment=7",
    )
    check(`Probe streamUrl via ffprobe and verify h264 1920x1080 + aac 48000Hz`(streamUrl))

    // Send SOAP SetAVTransportURI (video/MP2T) + Play through 127.0.0.1:14952.
    `Send DLNA SetAVTransportURI and Play`(control = "http://127.0.0.1:14952", uri = streamUrl)
    check(`GetTransportInfo returns PLAYING/OK and phone ss shows ESTAB from renderer.ip to :18080`())
}

fun stopChunKCast(room: String) {
    if (`Fetch http://127.0.0.1:14952/description.xml matches`(room)) {
        `Send DLNA Stop to http://127.0.0.1:14952`()
    }
    `Kill PC screen caster, remove adb forward/reverse, and kill/delete phone relay binary and log`()
}
```
