// swift-tools-version: 5.7
import PackageDescription

let package = Package(
    name: "SpotifyWrappedAutomation",
    platforms: [
        .macOS(.v12)
    ],
    products: [
        .executable(name: "RunTests", targets: ["RunTests"])
    ],
    targets: [
        .executableTarget(
            name: "RunTests",
            path: "Scripts/RunTests"
        )
    ]
)
