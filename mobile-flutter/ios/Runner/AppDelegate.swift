import CoreLocation
import Flutter
import UIKit

@main
@objc class AppDelegate: FlutterAppDelegate, FlutterImplicitEngineDelegate, CLLocationManagerDelegate {
  private let locationManager = CLLocationManager()
  private var pendingLocationResult: FlutterResult?

  override func application(
    _ application: UIApplication,
    didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?
  ) -> Bool {
    locationManager.delegate = self
    return super.application(application, didFinishLaunchingWithOptions: launchOptions)
  }

  func didInitializeImplicitFlutterEngine(_ engineBridge: FlutterImplicitEngineBridge) {
    GeneratedPluginRegistrant.register(with: engineBridge.pluginRegistry)
    // Location channel ("kadr/location"): coordinates go to Dart, which
    // matches the nearest supported country/city ON THE DEVICE.
    // Coordinates are never sent to the server.
    if let registrar = engineBridge.pluginRegistry.registrar(forPlugin: "KadrLocation") {
      let channel = FlutterMethodChannel(
        name: "kadr/location", binaryMessenger: registrar.messenger())
      channel.setMethodCallHandler { [weak self] call, result in
        if call.method == "getCurrentPosition" {
          self?.getCurrentPosition(result: result)
        } else {
          result(FlutterMethodNotImplemented)
        }
      }
    }
    // Share channel ("kadr/share"): opens the system share sheet
    // with the photographer profile link.
    if let registrar = engineBridge.pluginRegistry.registrar(forPlugin: "KadrShare") {
      let shareChannel = FlutterMethodChannel(
        name: "kadr/share", binaryMessenger: registrar.messenger())
      shareChannel.setMethodCallHandler { call, result in
        guard call.method == "shareText" else {
          result(FlutterMethodNotImplemented)
          return
        }
        let args = call.arguments as? [String: Any]
        let text = args?["text"] as? String ?? ""
        guard let root = UIApplication.shared.connectedScenes
          .compactMap({ ($0 as? UIWindowScene)?.keyWindow })
          .first?.rootViewController else {
          result(FlutterError(code: "UNAVAILABLE", message: "No root view controller", details: nil))
          return
        }
        let sheet = UIActivityViewController(activityItems: [text], applicationActivities: nil)
        // iPad needs an anchor or the popover crashes.
        sheet.popoverPresentationController?.sourceView = root.view
        sheet.popoverPresentationController?.sourceRect =
          CGRect(x: root.view.bounds.midX, y: root.view.bounds.midY, width: 0, height: 0)
        root.present(sheet, animated: true)
        result(nil)
      }
    }
  }

  private func getCurrentPosition(result: @escaping FlutterResult) {
    switch locationManager.authorizationStatus {
    case .authorizedWhenInUse, .authorizedAlways:
      pendingLocationResult = result
      locationManager.requestLocation()
    case .notDetermined:
      pendingLocationResult = result
      locationManager.requestWhenInUseAuthorization()
    default:
      result(FlutterError(code: "DENIED", message: "Location permission denied", details: nil))
    }
  }

  func locationManagerDidChangeAuthorization(_ manager: CLLocationManager) {
    guard let result = pendingLocationResult else { return }
    switch manager.authorizationStatus {
    case .authorizedWhenInUse, .authorizedAlways:
      manager.requestLocation()
    case .denied, .restricted:
      pendingLocationResult = nil
      result(FlutterError(code: "DENIED", message: "Location permission denied", details: nil))
    default:
      break
    }
  }

  func locationManager(_ manager: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
    guard let result = pendingLocationResult, let location = locations.last else { return }
    pendingLocationResult = nil
    result(["lat": location.coordinate.latitude, "lng": location.coordinate.longitude])
  }

  func locationManager(_ manager: CLLocationManager, didFailWithError error: Error) {
    guard let result = pendingLocationResult else { return }
    pendingLocationResult = nil
    result(FlutterError(code: "UNAVAILABLE", message: error.localizedDescription, details: nil))
  }
}
