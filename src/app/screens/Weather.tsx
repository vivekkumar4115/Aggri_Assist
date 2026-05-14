import { useState, useEffect } from "react";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Input } from "../components/ui/Input";
import { apiService } from "../services/apiService";
import {
  CloudRain,
  Droplets,
  Wind,
  Sun,
  Cloud,
  CloudDrizzle,
  Loader2,
  MapPin,
  Search,
  Navigation,
  Edit2,
} from "lucide-react";
import { motion } from "motion/react";
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

export function Weather() {
  const [weatherData, setWeatherData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [isEditing, setIsEditing] = useState(false);
  const [searchCity, setSearchCity] = useState("");

  const fetchWeather = async (lat?: number, lon?: number, q?: string) => {
    setLoading(true);
    try {
      const data = await apiService.getWeather(lat, lon, q);
      setWeatherData(data);
      setIsEditing(false);
    } catch (error) {
      console.error("Weather load error:", error);
      alert("Could not fetch weather. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const autoFetchLocation = () => {
    if (!navigator.geolocation) {
      alert("Geolocation is not supported by your browser");
      return;
    }

    setLoading(true);
    navigator.geolocation.getCurrentPosition(
      (position) => {
        fetchWeather(position.coords.latitude, position.coords.longitude);
      },
      (error) => {
        console.error("Geolocation error:", error);
        alert("Failed to get location. Using default.");
        fetchWeather();
      }
    );
  };

  useEffect(() => {
    fetchWeather();
  }, []);
  const weeklyForecast = [
    { day: "Mon", temp: 32, rain: 20, icon: Sun },
    { day: "Tue", temp: 30, rain: 45, icon: CloudRain },
    { day: "Wed", temp: 28, rain: 60, icon: CloudRain },
    { day: "Thu", temp: 29, rain: 35, icon: CloudDrizzle },
    { day: "Fri", temp: 31, rain: 15, icon: Cloud },
    { day: "Sat", temp: 33, rain: 10, icon: Sun },
    { day: "Sun", temp: 34, rain: 5, icon: Sun },
  ];

  const rainfallTrend = [
    { month: "Jan", rainfall: 65, average: 50 },
    { month: "Feb", rainfall: 45, average: 40 },
    { month: "Mar", rainfall: 80, average: 60 },
    { month: "Apr", rainfall: 120, average: 100 },
    { month: "May", rainfall: 95, average: 85 },
    { month: "Jun", rainfall: 150, average: 130 },
  ];

  return (
    <div className="min-h-screen bg-background pb-24">
      {/* Header */}
      <div className="bg-gradient-to-br from-accent to-primary p-6 rounded-b-3xl shadow-xl">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="flex items-center justify-between mb-4">
            <div>
              <h1 className="text-white text-3xl font-bold mb-1">
                Weather & Rainfall
              </h1>
              <div className="flex items-center gap-2 text-white/80">
                <MapPin className="h-4 w-4" />
                <p>{weatherData?.location || "Loading location..."}</p>
              </div>
            </div>
            <div className="flex gap-2">
              <button
                onClick={autoFetchLocation}
                className="bg-white/20 p-2 rounded-full text-white hover:bg-white/30 transition-colors"
                title="Auto-detect location"
              >
                <Navigation className="h-5 w-5" />
              </button>
              <button
                onClick={() => setIsEditing(!isEditing)}
                className="bg-white/20 p-2 rounded-full text-white hover:bg-white/30 transition-colors"
                title="Edit location"
              >
                <Edit2 className="h-5 w-5" />
              </button>
            </div>
          </div>

          {isEditing && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              className="mt-4"
            >
              <div className="flex gap-2">
                <Input
                  placeholder="Enter city name..."
                  value={searchCity}
                  onChange={(e) => setSearchCity(e.target.value)}
                  onKeyPress={(e) => e.key === "Enter" && fetchWeather(undefined, undefined, searchCity)}
                  className="bg-white/10 border-white/20 text-white placeholder:text-white/50"
                />
                <Button 
                  onClick={() => fetchWeather(undefined, undefined, searchCity)}
                  className="bg-white text-primary hover:bg-white/90"
                >
                  <Search className="h-4 w-4" />
                </Button>
              </div>
            </motion.div>
          )}
        </motion.div>
      </div>

      <div className="p-6 space-y-6">
        {loading ? (
          <div className="flex items-center justify-center p-12">
            <Loader2 className="h-8 w-8 text-primary animate-spin" />
          </div>
        ) : (
          <>
            {/* Current Weather Stats */}
            <div className="grid grid-cols-3 gap-4">
              <Card className="p-4 text-center bg-gradient-to-br from-blue-50 to-cyan-50">
                <Droplets className="h-8 w-8 text-accent mx-auto mb-2" />
                <p className="text-2xl font-bold text-accent">{weatherData?.humidity}%</p>
                <p className="text-xs text-muted-foreground">Humidity</p>
              </Card>

              <Card className="p-4 text-center bg-gradient-to-br from-green-50 to-emerald-50">
                <Sun className="h-8 w-8 text-primary mx-auto mb-2" />
                <p className="text-2xl font-bold text-primary">{weatherData?.temperature}°C</p>
                <p className="text-xs text-muted-foreground">Temperature</p>
              </Card>

              <Card className="p-4 text-center bg-gradient-to-br from-purple-50 to-pink-50">
                <Wind className="h-8 w-8 text-chart-4 mx-auto mb-2" />
                <p className="text-2xl font-bold text-chart-4">{weatherData?.wind_speed}</p>
                <p className="text-xs text-muted-foreground">km/h</p>
              </Card>
            </div>

        {/* Weekly Forecast */}
        <div>
          <h2 className="text-xl font-bold mb-4">7-Day Forecast</h2>
          <div className="grid grid-cols-7 gap-2">
            {weeklyForecast.map((day, index) => (
              <motion.div
                key={day.day}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.05 }}
              >
                <Card className="p-3 text-center hover:shadow-lg transition-shadow">
                  <p className="text-xs text-muted-foreground mb-2">
                    {day.day}
                  </p>
                  <day.icon className="h-8 w-8 text-primary mx-auto mb-2" />
                  <p className="font-bold mb-1">{day.temp}°</p>
                  <div className="flex items-center justify-center gap-1">
                    <Droplets className="h-3 w-3 text-accent" />
                    <span className="text-xs text-accent">{day.rain}%</span>
                  </div>
                </Card>
              </motion.div>
            ))}
          </div>
        </div>

        {/* Rainfall Trend */}
        <Card className="p-6">
          <h3 className="text-lg font-bold mb-4">Rainfall Trend</h3>
          <ResponsiveContainer width="100%" height={250}>
            <AreaChart data={rainfallTrend}>
              <defs>
                <linearGradient id="rainfallGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#2E7D32" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#2E7D32" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
              <XAxis dataKey="month" tick={{ fill: "#6B7280" }} />
              <YAxis tick={{ fill: "#6B7280" }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#fff",
                  border: "1px solid #E5E7EB",
                  borderRadius: "12px",
                }}
              />
              <Area
                type="monotone"
                dataKey="rainfall"
                stroke="#2E7D32"
                strokeWidth={3}
                fill="url(#rainfallGradient)"
              />
              <Line
                type="monotone"
                dataKey="average"
                stroke="#9CA3AF"
                strokeWidth={2}
                strokeDasharray="5 5"
                dot={false}
              />
            </AreaChart>
          </ResponsiveContainer>
          <div className="flex items-center justify-center gap-6 mt-4">
            <div className="flex items-center gap-2">
              <div className="w-4 h-4 bg-primary rounded" />
              <span className="text-sm text-muted-foreground">Actual</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-4 h-1 bg-gray-400" />
              <span className="text-sm text-muted-foreground">Average</span>
            </div>
          </div>
        </Card>

        {/* Weather Alerts */}
        <Card className="p-4 bg-gradient-to-r from-amber-50 to-orange-50 border-orange-200">
          <div className="flex items-start gap-3">
            <div className="bg-chart-4/20 p-2 rounded-xl">
              <CloudRain className="h-6 w-6 text-chart-4" />
            </div>
            <div>
              <h4 className="font-bold mb-1">Heavy Rainfall Alert</h4>
              <p className="text-sm text-muted-foreground">
                Expect heavy rainfall in the next 48 hours. Plan your farming
                activities accordingly.
              </p>
            </div>
          </div>
        </Card>
      </>
    )}
  </div>
</div>
  );
}
