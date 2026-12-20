var n = readings.values.size();
if (n < 6) {
    // too little data to see a trend yet
    return {"ts": ctx.latestTs, "values": {"minutes_to_limit": -1, "risk": 0}};
}

// fit a straight line through the readings, with time in minutes
var start = readings.values[0].ts;
var sumX = 0.0;
var sumY = 0.0;
var sumXY = 0.0;
var sumXX = 0.0;
var x = 0.0;
foreach (p : readings.values) {
    x = (p.ts - start) / 60000.0;
    sumX += x;
    sumY += p.value;
    sumXY += x * p.value;
    sumXX += x * x;
}
var rise = (n * sumXY - sumX * sumY) / (n * sumXX - sumX * sumX);
// after the loop, x is the time of the newest reading
var current = sumY / n + rise * (x - sumX / n);  // value of the line right now

var minutes = -1.0;  // -1 = not heading for the limit
if (current >= limit) {
    minutes = 0.0;
} else if (rise > 0) {
    minutes = (limit - current) / rise;
}

var risk = 0;
if (minutes >= 0 && minutes <= warn_minutes) {
    risk = 1;
}

return {
    "ts": ctx.latestTs,
    "values": {
        "rise_per_min": Math.round(rise * 100) / 100.0,
        "predicted": Math.round((current + rise * warn_minutes) * 10) / 10.0,
        "minutes_to_limit": Math.round(minutes * 10) / 10.0,
        "risk": risk
    }
};
