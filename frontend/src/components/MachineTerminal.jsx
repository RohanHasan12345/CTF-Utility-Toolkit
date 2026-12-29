import { useEffect, useRef, useState } from "react";
import { Terminal } from "xterm";
import { FitAddon } from "@xterm/addon-fit";
import "xterm/css/xterm.css";
import "./MachineTerminal.css";

// Browser terminal. All terminal traffic is relayed by FastAPI;
// the frontend never connects to the Docker daemon directly.
export default function MachineTerminal({ instanceId }) {
    const hostRef = useRef(null);
    const terminalRef = useRef(null);
    const socketRef = useRef(null);
    const [connection, setConnection] = useState("connecting");
    const [retryCount, setRetryCount] = useState(0);

    useEffect(() => {
        if (!hostRef.current || !instanceId) return undefined;

        const terminal = new Terminal({
            cursorBlink: true,
            convertEol: true,
            fontFamily: 'Consolas, "Courier New", monospace',
            fontSize: 13,
            theme: {
                background: "#080d12",
                foreground: "#d6e2ec",
                cursor: "#00e6a0",
                selectionBackground: "#24483e",
            },
        });
        const fit = new FitAddon();
        terminal.loadAddon(fit);
        terminal.open(hostRef.current);
        fit.fit();
        terminalRef.current = terminal;

        const token = localStorage.getItem("access_token");
        const apiHost = window.location.hostname === "localhost"
            ? "127.0.0.1"
            : window.location.hostname;
        const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
        const socket = new WebSocket(
            `${protocol}//${apiHost}:8000/api/instances/${instanceId}/terminal`
        );
        socketRef.current = socket;

        socket.onopen = () => {
            setConnection("authenticating");
            socket.send(JSON.stringify({ token: token || "" }));
        };
        socket.onmessage = (event) => {
            if (typeof event.data === "string") {
                if (event.data.includes("Connected to your isolated Linux machine")) {
                    setConnection("connected");
                }
                terminal.write(event.data);
            }
        };
        socket.onerror = () => setConnection("error");
        socket.onclose = () => setConnection("disconnected");

        const inputSubscription = terminal.onData((data) => {
            if (socket.readyState === WebSocket.OPEN) socket.send(data);
        });

        const resizeObserver = new ResizeObserver(() => {
            try { fit.fit(); } catch { /* Ignore transient layout sizes. */ }
        });
        resizeObserver.observe(hostRef.current);

        terminal.focus();
        return () => {
            inputSubscription.dispose();
            resizeObserver.disconnect();
            socket.close();
            terminal.dispose();
            terminalRef.current = null;
            socketRef.current = null;
        };
    }, [instanceId, retryCount]);

    return (
        <div className="machine-terminal-shell">
            <div className="machine-terminal-header">
                <span>LINUX TERMINAL</span>
                <span className={`terminal-connection ${connection}`}>{connection}</span>
            </div>
            <div className="machine-terminal" ref={hostRef} />
            {(connection === "error" || connection === "disconnected") && (\n                <div className="terminal-error">\n                    <span>Terminal connection closed. Your machine may still be running.</span>\n                    <button type="button" onClick={() => { setConnection("connecting"); setRetryCount(value => value + 1); }}>Reconnect terminal</button>\n                </div>\n            )}
        </div>
    );
}
