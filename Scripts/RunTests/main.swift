import Foundation

/// Runs the Django test suite so the project stays presentation-ready.
@main
struct RunTests {
    static func main() throws {
        let process = Process()
        process.executableURL = URL(fileURLWithPath: "/usr/bin/env")
        process.arguments = ["python3", "manage.py", "test"]
        process.currentDirectoryURL = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)

        let stdout = Pipe()
        let stderr = Pipe()
        process.standardOutput = stdout
        process.standardError = stderr

        try process.run()
        process.waitUntilExit()

        let outputData = stdout.fileHandleForReading.readDataToEndOfFile()
        if let output = String(data: outputData, encoding: .utf8) {
            print(output)
        }

        let errorData = stderr.fileHandleForReading.readDataToEndOfFile()
        if let errors = String(data: errorData, encoding: .utf8), !errors.isEmpty {
            fputs(errors, stderr)
        }

        if process.terminationStatus != 0 {
            throw NSError(domain: "RunTests", code: Int(process.terminationStatus), userInfo: [
                NSLocalizedDescriptionKey: "manage.py test exited with status \(process.terminationStatus)"
            ])
        }
    }
}
