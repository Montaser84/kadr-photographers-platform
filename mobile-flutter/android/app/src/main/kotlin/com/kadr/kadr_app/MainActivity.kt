package com.kadr.kadr_app

import android.Manifest
import android.content.ContentValues
import android.content.Intent
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import java.io.File
import java.io.FileOutputStream
import android.content.pm.PackageManager
import android.location.Location
import android.location.LocationListener
import android.location.LocationManager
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
    private var pendingSave: Triple<String, ByteArray, MethodChannel.Result>? = null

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
                } else if (call.method == "saveImage") {
                    // Save the QR barcode PNG into the Downloads folder
                    // so the photographer can print it on a card/banner.
                    val filename = (call.argument<String>("filename")
                        ?: "kadr-qr.png").replace(Regex("[^A-Za-z0-9._-]"), "_")
                    val bytes = call.argument<ByteArray>("bytes")
                    if (bytes == null) {
                        result.error("BAD_ARGS", "No image bytes", null)
                    } else {
                        saveImageToDownloads(filename, bytes, result)
                    }
                } else {
                    result.notImplemented()
                }
            }
    }

    private fun saveImageToDownloads(
        filename: String,
        bytes: ByteArray,
        result: MethodChannel.Result
    ) {
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                val values = ContentValues().apply {
                    put(MediaStore.Downloads.DISPLAY_NAME, filename)
                    put(MediaStore.Downloads.MIME_TYPE, "image/png")
                    put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)
                    put(MediaStore.Downloads.IS_PENDING, 1)
                }
                val uri = contentResolver.insert(
                    MediaStore.Downloads.EXTERNAL_CONTENT_URI, values
                ) ?: throw IllegalStateException("Could not create download")
                contentResolver.openOutputStream(uri)?.use { it.write(bytes) }
                    ?: throw IllegalStateException("Could not open download")
                values.clear()
                values.put(MediaStore.Downloads.IS_PENDING, 0)
                contentResolver.update(uri, values, null, null)
                result.success(null)
            } else if (ContextCompat.checkSelfPermission(
                    this, Manifest.permission.WRITE_EXTERNAL_STORAGE
                ) == PackageManager.PERMISSION_GRANTED
            ) {
                writeLegacyDownload(filename, bytes)
                result.success(null)
            } else {
                pendingSave = Triple(filename, bytes, result)
                ActivityCompat.requestPermissions(
                    this,
                    arrayOf(Manifest.permission.WRITE_EXTERNAL_STORAGE),
                    4102
                )
            }
        } catch (e: Exception) {
            result.error("SAVE_FAILED", e.message, null)
        }
    }

    private fun writeLegacyDownload(filename: String, bytes: ByteArray) {
        val dir = Environment.getExternalStoragePublicDirectory(
            Environment.DIRECTORY_DOWNLOADS
        )
        if (!dir.exists()) dir.mkdirs()
        FileOutputStream(File(dir, filename)).use { it.write(bytes) }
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
        if (requestCode == 4102) {
            val save = pendingSave ?: return
            pendingSave = null
            if (grantResults.any { it == PackageManager.PERMISSION_GRANTED }) {
                try {
                    writeLegacyDownload(save.first, save.second)
                    save.third.success(null)
                } catch (e: Exception) {
                    save.third.error("SAVE_FAILED", e.message, null)
                }
            } else {
                save.third.error("DENIED", "Storage permission denied", null)
            }
            return
        }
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
