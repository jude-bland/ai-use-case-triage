import Cocoa
import WebKit

let appName = "AI Use Case Triage"
let fm = FileManager.default
let support = fm.homeDirectoryForCurrentUser.appendingPathComponent("Library/Application Support/\(appName)")
let venv = support.appendingPathComponent("venv")
let venvPython = venv.appendingPathComponent("bin/python")
let resources = Bundle.main.resourceURL!.appendingPathComponent("app")

@discardableResult
func run(_ exe: String, _ args: [String], cwd: URL? = nil) -> (Int32, String) {
    let p = Process()
    p.executableURL = URL(fileURLWithPath: exe)
    p.arguments = args
    p.currentDirectoryURL = cwd
    let pipe = Pipe(); p.standardOutput = pipe; p.standardError = pipe
    do { try p.run() } catch { return (-1, "\(error)") }
    let data = pipe.fileHandleForReading.readDataToEndOfFile()
    p.waitUntilExit()
    return (p.terminationStatus, String(data: data, encoding: .utf8) ?? "")
}

func findPython() -> String? {
    let candidates = ["/opt/homebrew/bin/python3", "/usr/local/bin/python3",
                      "/Library/Frameworks/Python.framework/Versions/Current/bin/python3", "/usr/bin/python3"]
    for c in candidates where fm.isExecutableFile(atPath: c) {
        let (s, _) = run(c, ["-c", "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)"])
        if s == 0 { return c }
    }
    return nil
}

func freePort() -> Int {
    let s = socket(AF_INET, SOCK_STREAM, 0)
    var addr = sockaddr_in(); addr.sin_family = sa_family_t(AF_INET); addr.sin_addr.s_addr = inet_addr("127.0.0.1"); addr.sin_port = 0
    var len = socklen_t(MemoryLayout<sockaddr_in>.size)
    withUnsafeMutablePointer(to: &addr) { $0.withMemoryRebound(to: sockaddr.self, capacity: 1) { _ = bind(s, $0, len); _ = getsockname(s, $0, &len) } }
    let port = Int(UInt16(bigEndian: addr.sin_port)); close(s); return port
}

class AppDelegate: NSObject, NSApplicationDelegate, WKNavigationDelegate, WKUIDelegate {
    var window: NSWindow!
    var web: WKWebView!
    var status: NSTextField!
    var server: Process?

    func applicationDidFinishLaunching(_ n: Notification) {
        let menu = NSMenu(); let item = NSMenuItem(); menu.addItem(item); let sub = NSMenu(); item.submenu = sub
        sub.addItem(withTitle: "Reload", action: #selector(reload), keyEquivalent: "r")
        sub.addItem(withTitle: "Quit \(appName)", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        let edit = NSMenuItem(); menu.addItem(edit); let es = NSMenu(title: "Edit"); edit.submenu = es
        es.addItem(withTitle: "Cut", action: #selector(NSText.cut(_:)), keyEquivalent: "x")
        es.addItem(withTitle: "Copy", action: #selector(NSText.copy(_:)), keyEquivalent: "c")
        es.addItem(withTitle: "Paste", action: #selector(NSText.paste(_:)), keyEquivalent: "v")
        es.addItem(withTitle: "Select All", action: #selector(NSText.selectAll(_:)), keyEquivalent: "a")
        NSApp.mainMenu = menu

        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1280, height: 860),
                          styleMask: [.titled, .closable, .miniaturizable, .resizable], backing: .buffered, defer: false)
        window.title = appName; window.center(); window.setFrameAutosaveName("main")
        web = WKWebView(frame: .zero); web.navigationDelegate = self; web.uiDelegate = self
        status = NSTextField(labelWithString: "Starting…"); status.alignment = .center; status.font = .systemFont(ofSize: 15)
        let box = NSView(); window.contentView = box
        for v in [web!, status!] { v.translatesAutoresizingMaskIntoConstraints = false; box.addSubview(v) }
        NSLayoutConstraint.activate([
            web.topAnchor.constraint(equalTo: box.topAnchor), web.bottomAnchor.constraint(equalTo: box.bottomAnchor),
            web.leadingAnchor.constraint(equalTo: box.leadingAnchor), web.trailingAnchor.constraint(equalTo: box.trailingAnchor),
            status.centerXAnchor.constraint(equalTo: box.centerXAnchor), status.centerYAnchor.constraint(equalTo: box.centerYAnchor)])
        web.isHidden = true
        window.makeKeyAndOrderFront(nil); NSApp.activate(ignoringOtherApps: true)
        DispatchQueue.global().async { self.boot() }
    }

    func say(_ s: String) { DispatchQueue.main.async { self.status.stringValue = s } }
    func fail(_ s: String) {
        DispatchQueue.main.async {
            let a = NSAlert(); a.messageText = "\(appName) couldn't start"; a.informativeText = s; a.runModal(); NSApp.terminate(nil)
        }
    }

    func boot() {
        try? fm.createDirectory(at: support, withIntermediateDirectories: true)
        if !fm.isExecutableFile(atPath: venvPython.path) || run(venvPython.path, ["-c", "import streamlit, pandas"]).0 != 0 {
            guard let py = findPython() else { return fail("Python 3.10 or newer is required. Install it from python.org or with Homebrew, then reopen the app.") }
            say("First launch: setting up (this takes a minute)…")
            let (s1, o1) = run(py, ["-m", "venv", venv.path])
            if s1 != 0 { return fail("Could not create environment:\n\(o1)") }
            let (s2, o2) = run(venvPython.path, ["-m", "pip", "install", "--quiet", "streamlit>=1.38", "pandas>=2.0"])
            if s2 != 0 { return fail("Could not install dependencies (are you online?):\n\(o2.suffix(800))") }
        }
        say("Starting…")
        let port = freePort()
        let p = Process()
        p.executableURL = venvPython
        p.arguments = ["-m", "streamlit", "run", resources.appendingPathComponent("app.py").path,
                       "--server.port", "\(port)", "--server.address", "127.0.0.1", "--server.headless", "true",
                       "--browser.gatherUsageStats", "false", "--theme.base", "light", "--theme.primaryColor", "#1d70b8", "--theme.textColor", "#0b0c0c", "--theme.backgroundColor", "#ffffff", "--theme.secondaryBackgroundColor", "#f3f2f1", "--global.developmentMode", "false"]
        p.currentDirectoryURL = support   // register.db is created here
        p.standardOutput = FileHandle.nullDevice; p.standardError = FileHandle.nullDevice
        do { try p.run() } catch { return fail("\(error)") }
        server = p
        let url = URL(string: "http://127.0.0.1:\(port)/_stcore/health")!
        for _ in 0..<120 {
            if let d = try? Data(contentsOf: url), String(data: d, encoding: .utf8) == "ok" {
                DispatchQueue.main.async {
                    self.web.load(URLRequest(url: URL(string: "http://127.0.0.1:\(port)")!))
                    self.web.isHidden = false; self.status.isHidden = true
                }
                return
            }
            Thread.sleep(forTimeInterval: 0.5)
        }
        fail("The server didn't respond.")
    }

    @objc func reload() { web.reload() }
    func webView(_ w: WKWebView, decidePolicyFor a: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        if let u = a.request.url, let h = u.host, h != "127.0.0.1", a.navigationType == .linkActivated {
            NSWorkspace.shared.open(u); decisionHandler(.cancel)
        } else { decisionHandler(.allow) }
    }
    func webView(_ w: WKWebView, createWebViewWith c: WKWebViewConfiguration, for a: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let u = a.request.url { NSWorkspace.shared.open(u) }; return nil
    }
    func applicationShouldTerminateAfterLastWindowClosed(_ s: NSApplication) -> Bool { true }
    func applicationWillTerminate(_ n: Notification) { server?.terminate() }
}

let app = NSApplication.shared
let delegate = AppDelegate()
app.delegate = delegate
app.setActivationPolicy(.regular)
app.run()
