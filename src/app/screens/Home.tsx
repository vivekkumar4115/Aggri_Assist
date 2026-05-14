import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import {
  Sun,
  CloudRain,
  Droplets,
  Wind,
  Camera,
  Award,
  TrendingUp,
  AlertCircle,
  Leaf,
  ChevronRight,
} from "lucide-react";
import { motion } from "motion/react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

interface HomeProps {
  onNavigate: (screen: string) => void;
}

export function Home({ onNavigate }: HomeProps) {
  const rainfallData = [
    { month: "Jan", rainfall: 65 },
    { month: "Feb", rainfall: 45 },
    { month: "Mar", rainfall: 80 },
    { month: "Apr", rainfall: 120 },
    { month: "May", rainfall: 95 },
    { month: "Jun", rainfall: 150 },
  ];

  const quickActions = [
    {
      icon: Camera,
      label: "Scan Crop",
      color: "bg-primary",
      screen: "scanner",
    },
    { icon: Award, label: "Schemes", color: "bg-secondary", screen: "schemes" },
    {
      icon: CloudRain,
      label: "Weather",
      color: "bg-accent",
      screen: "weather",
    },
    { icon: Leaf, label: "Tips", color: "bg-chart-4", screen: "home" },
  ];

  return (
    <div className="min-h-screen bg-background pb-24">
      {/* Header */}
      <div className="bg-gradient-to-br from-primary to-secondary p-6 rounded-b-3xl shadow-xl">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <p className="text-white/80 text-sm mb-1">Welcome back,</p>
          <h1 className="text-white text-3xl font-bold mb-4">Ramesh Kumar</h1>

          {/* Weather Widget */}
          <Card className="bg-white/20 backdrop-blur-xl border-white/30">
            <div className="p-4 flex items-center justify-between">
              <div className="flex items-center gap-4">
                <Sun className="h-12 w-12 text-yellow-300" />
                <div>
                  <p className="text-white text-3xl font-bold">32°C</p>
                  <p className="text-white/80 text-sm">Partly Cloudy</p>
                </div>
              </div>
              <div className="text-right">
                <div className="flex items-center gap-2 text-white/80 text-sm mb-1">
                  <Droplets className="h-4 w-4" />
                  <span>65%</span>
                </div>
                <div className="flex items-center gap-2 text-white/80 text-sm">
                  <Wind className="h-4 w-4" />
                  <span>12 km/h</span>
                </div>
              </div>
            </div>
          </Card>
        </motion.div>
      </div>

      <div className="p-6 space-y-6">
        {/* Quick Actions */}
        <div>
          <h2 className="text-xl font-bold mb-4">Quick Actions</h2>
          <div className="grid grid-cols-4 gap-3">
            {quickActions.map((action, index) => (
              <motion.button
                key={action.label}
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: index * 0.1 }}
                onClick={() => onNavigate(action.screen)}
                className="flex flex-col items-center gap-2"
              >
                <div
                  className={`${action.color} w-16 h-16 rounded-2xl flex items-center justify-center shadow-lg hover:scale-105 transition-transform`}
                >
                  <action.icon className="h-8 w-8 text-white" />
                </div>
                <span className="text-xs text-foreground">{action.label}</span>
              </motion.button>
            ))}
          </div>
        </div>

        {/* Rainfall Analytics */}
        <Card className="p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-bold">Rainfall Analytics</h3>
            <button
              onClick={() => onNavigate("weather")}
              className="text-sm text-primary flex items-center gap-1"
            >
              View All <ChevronRight className="h-4 w-4" />
            </button>
          </div>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={rainfallData}>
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
              <Bar dataKey="rainfall" fill="#2E7D32" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>

        {/* Farm Health */}
        <div>
          <h2 className="text-xl font-bold mb-4">Farm Health</h2>
          <div className="grid grid-cols-2 gap-4">
            <Card className="p-4 bg-gradient-to-br from-green-50 to-emerald-50 border-green-200">
              <div className="flex items-center gap-3 mb-2">
                <div className="bg-primary/10 p-2 rounded-xl">
                  <TrendingUp className="h-5 w-5 text-primary" />
                </div>
                <span className="text-sm text-muted-foreground">
                  Healthy Crops
                </span>
              </div>
              <p className="text-2xl font-bold text-primary">87%</p>
            </Card>

            <Card className="p-4 bg-gradient-to-br from-orange-50 to-amber-50 border-orange-200">
              <div className="flex items-center gap-3 mb-2">
                <div className="bg-chart-4/10 p-2 rounded-xl">
                  <AlertCircle className="h-5 w-5 text-chart-4" />
                </div>
                <span className="text-sm text-muted-foreground">
                  Alerts
                </span>
              </div>
              <p className="text-2xl font-bold text-chart-4">3</p>
            </Card>
          </div>
        </div>

        {/* Crop Scanner CTA */}
        <Card className="p-6 bg-gradient-to-br from-primary to-secondary overflow-hidden relative">
          <div className="absolute top-0 right-0 w-32 h-32 bg-white/10 rounded-full -translate-y-1/2 translate-x-1/2" />
          <div className="relative z-10">
            <Camera className="h-12 w-12 text-white mb-3" />
            <h3 className="text-xl font-bold text-white mb-2">
              Scan Your Crops
            </h3>
            <p className="text-white/80 mb-4 text-sm">
              Detect diseases early with AI-powered analysis
            </p>
            <Button
              variant="outline"
              className="bg-white text-primary border-white hover:bg-white/90"
              onClick={() => onNavigate("scanner")}
            >
              Start Scanning
            </Button>
          </div>
        </Card>

        {/* Government Schemes */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-bold">Government Schemes</h2>
            <button
              onClick={() => onNavigate("schemes")}
              className="text-sm text-primary flex items-center gap-1"
            >
              View All <ChevronRight className="h-4 w-4" />
            </button>
          </div>
          <Card className="p-4 hover:shadow-xl transition-shadow">
            <div className="flex items-start gap-4">
              <div className="bg-secondary/10 p-3 rounded-2xl">
                <Award className="h-6 w-6 text-secondary" />
              </div>
              <div className="flex-1">
                <h4 className="font-bold mb-1">PM-KISAN Scheme</h4>
                <p className="text-sm text-muted-foreground mb-2">
                  Direct income support to farmers
                </p>
                <span className="inline-block px-3 py-1 bg-green-100 text-green-700 text-xs rounded-full">
                  Eligible
                </span>
              </div>
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}
