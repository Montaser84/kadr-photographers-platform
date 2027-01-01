package com.kadr.kadr_app

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.location.Location
import android.location.LocationListener
import android.location.LocationManager
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

/// Location channel ("kadr/location"): asks for the location permission
/// and returns the current coordinates to Dart, which matches the
/// nearest supported country/city ON THE DEVICE. Coordinates are never
/// sent to the server.
class MainActivity : FlutterActivity() {
    private var pendingResult: MethodChannel.Result? = null

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "kadr/location")
            .setMethodCallHandler { call, result ->
                if (call.method == "getCurrentPosition") {
                    getCurrentPosition(result)
                } else {
                    result.notImplemented()
                }
            }
        // Share channel ("kadr/share"): opens the system share sheet
        // with the photographer profile link.
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "kadr/share")
            .setMethodCallHandler { call, result ->
                if (call.method == "shareText") {
                    val title = call.argument<String>("title") ?: "كادر"
                    val text = call.argument<String>("text") ?: ""
                    val send = Intent(Intent.ACTION_SEND).apply {
                        type = "text/plain"
                        putExtra(Intent.EXTRA_SUBJECT, title)
                        putExtra(Intent.EXTRA_TEXT, text)
                    }
                    startActivity(Intent.createChooser(send, title))
                    result.success(null)
                } else {
                    result.notImplemented()
                }
            }
        // Video editor channel ("kadr/librecuts"): opens the LibreCuts
        // editor library inside Kadr (the «🎬 مونتاج فيديو» button).
        // The editor needs Android 8+; below that Dart falls back to
        // the site editor. No login token is ever passed to the editor.
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "kadr/librecuts")
            .setMethodCallHandler { call, result ->
                if (call.method == "openEditor") {
                    if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) {
                        result.error(
                            "UNSUPPORTED",
                            "LibreCuts editor needs Android 8 or newer",
                            null
                        )
                    } else {
                        try {
                            val editor = Intent().setClassName(
                                this,
                                "com.tharunbirla.librecuts.MainActivity"
                            )
                            startActivity(editor)
                            result.success(true)
                        } catch (e: Exception) {
                            result.error("UNAVAILABLE", e.message, null)
                        }
                    }
                } else {
                    result.notImplemented()
                }
            }
    }

    private fun hasLocationPermission(): Boolean {
        val fine = ContextCompat.checkSelfPermission(
            this, Manifest.permission.ACCESS_FINE_LOCATION
        ) == PackageManager.PERMISSION_GRANTED
        val coarse = ContextCompat.checkSelfPermission(
            this, Manifest.permission.ACCESS_COARSE_LOCATION
        ) == PackageManager.PERMISSION_GRANTED
        return fine || coarse
    }

    private fun getCurrentPosition(result: MethodChannel.Result) {
        if (!hasLocationPermission()) {
            pendingResult = result
            ActivityCompat.requestPermissions(
                this,
                arrayOf(
                    Manifest.permission.ACCESS_FINE_LOCATION,
                    Manifest.permission.ACCESS_COARSE_LOCATION
                ),
                4101
            )
            return
        }
        fetchLocation(result)
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode != 4101) return
        val result = pendingResult ?: return
        pendingResult = null
        if (grantResults.any { it == PackageManager.PERMISSION_GRANTED }) {
            fetchLocation(result)
        } else {
            result.error("DENIED", "Location permission denied", null)
        }
    }

    private fun fetchLocation(result: MethodChannel.Result) {
        try {
            val lm = getSystemService(LOCATION_SERVICE) as LocationManager
            val providers = listOf(
                LocationManager.GPS_PROVIDER,
                LocationManager.NETWORK_PROVIDER,
                LocationManager.PASSIVE_PROVIDER
            ).filter { lm.isProviderEnabled(it) }

            var best: Location? = null
            for (provider in providers) {
                val loc = try {
                    lm.getLastKnownLocation(provider)
                } catch (e: SecurityException) {
                    null
                }
                if (loc != null && (best == null || loc.time > best!!.time)) best = loc
            }
            if (best != null && System.currentTimeMillis() - best!!.time < 10 * 60 * 1000) {
                result.success(mapOf("lat" to best!!.latitude, "lng" to best!!.longitude))
                return
            }
            if (providers.isEmpty()) {
                result.error("UNAVAILABLE", "Location is turned off", null)
                return
            }

            var done = false
            val listener = object : LocationListener {
                override fun onLocationChanged(location: Location) {
                    if (done) return
                    done = true
                    try { lm.removeUpdates(this) } catch (e: Exception) { }
                    result.success(mapOf("lat" to location.latitude, "lng" to location.longitude))
                }

                @Deprecated("Deprecated in Android")
                override fun onStatusChanged(provider: String?, status: Int, extras: Bundle?) { }

                override fun onProviderEnabled(provider: String) { }

                override fun onProviderDisabled(provider: String) { }
            }
            for (provider in providers) {
                try {
                    lm.requestLocationUpdates(provider, 0L, 0f, listener, Looper.getMainLooper())
                } catch (e: Exception) { }
            }
            Handler(Looper.getMainLooper()).postDelayed({
                if (!done) {
                    done = true
                    try { lm.removeUpdates(listener) } catch (e: Exception) { }
                    if (best != null) {
                        result.success(mapOf("lat" to best!!.latitude, "lng" to best!!.longitude))
                    } else {
                        result.error("UNAVAILABLE", "Could not get location", null)
                    }
                }
            }, 10000)
        } catch (e: SecurityException) {
            result.error("DENIED", "Location permission denied", null)
        } catch (e: Exception) {
            result.error("UNAVAILABLE", e.message, null)
        }
    }
}
