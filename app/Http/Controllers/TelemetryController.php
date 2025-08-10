<?php

namespace App\Http\Controllers;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Carbon\Carbon;
use App\Models\TelemetryData;

class TelemetryController extends Controller
{
    private array $telemetryData = [];

    public function store(Request $request)
    {
        $threshold = DB::table('thresholds')->first();

        if (!$threshold) {
            return response()->json([
                'status' => 'skipped',
                'message' => 'No thresholds defined.'
            ], 200);
        }

        $temperature = $request->input('temperature');
        $humidity = $request->input('humidity');

        $tempType = TelemetryData::classifyThreshold($temperature, $threshold->temp_min, $threshold->temp_max);
        $humidityType = TelemetryData::classifyThreshold($humidity, $threshold->humidity_min, $threshold->humidity_max);

        $now = Carbon::now()->toDateTimeString();

        $this->telemetryData = [
            'temperature' => $temperature,
            'humidity' => $humidity,
            'measured_at' => $now,
            'threshold_temp_type' => $tempType,
            'threshold_humidity_type' => $humidityType,
            'thresholds_defined' => $threshold->temp_min . '-' . $threshold->temp_max . '/' . $threshold->humidity_min . '-' . $threshold->humidity_max,
            'created_at' => $now,
            'updated_at' => $now,
        ];

        DB::insert(
            "INSERT INTO telemetry_data 
                (temperature, humidity, measured_at, threshold_temp_type, threshold_humidity_type, thresholds_defined, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            array_values($this->telemetryData)
        );

        return response()->json([
            'status' => 'success',
            'data' => $this->telemetryData
        ], 200);
    }
}