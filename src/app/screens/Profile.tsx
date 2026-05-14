import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import {
  User,
  MapPin,
  Sprout,
  Calendar,
  TrendingUp,
  Award,
  Settings,
} from "lucide-react";
import { motion } from "motion/react";

interface ProfileProps {
  onNavigate: (screen: string) => void;
}

export function Profile({ onNavigate }: ProfileProps) {
  const farmerData = {
    name: "Ramesh Kumar",
    location: "Mumbai, Maharashtra",
    farmSize: "5 acres",
    experience: "15 years",
    crops: ["Rice", "Wheat", "Cotton"],
    joinDate: "January 2024",
  };

  const stats = [
    {
      label: "Total Scans",
      value: "45",
      icon: TrendingUp,
      bgColor: "bg-primary/10",
      textColor: "text-primary",
    },
    {
      label: "Healthy Crops",
      value: "87%",
      icon: Sprout,
      bgColor: "bg-secondary/10",
      textColor: "text-secondary",
    },
    {
      label: "Schemes Applied",
      value: "8",
      icon: Award,
      bgColor: "bg-accent/10",
      textColor: "text-accent",
    },
  ];

  return (
    <div className="min-h-screen bg-background pb-24">
      {/* Header */}
      <div className="bg-gradient-to-br from-primary to-secondary p-6 rounded-b-3xl shadow-xl">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center"
        >
          <div className="w-24 h-24 bg-white rounded-full mx-auto mb-4 flex items-center justify-center shadow-xl">
            <User className="h-12 w-12 text-primary" />
          </div>
          <h1 className="text-white text-2xl font-bold mb-1">
            {farmerData.name}
          </h1>
          <div className="flex items-center justify-center gap-2 text-white/80">
            <MapPin className="h-4 w-4" />
            <span>{farmerData.location}</span>
          </div>
        </motion.div>
      </div>

      <div className="p-6 space-y-6">
        {/* Stats */}
        <div className="grid grid-cols-3 gap-3">
          {stats.map((stat, index) => (
            <motion.div
              key={stat.label}
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: index * 0.1 }}
            >
              <Card className="p-4 text-center">
                <div
                  className={`${stat.bgColor} w-10 h-10 rounded-2xl flex items-center justify-center mx-auto mb-2`}
                >
                  <stat.icon className={`h-5 w-5 ${stat.textColor}`} />
                </div>
                <p className="text-xl font-bold mb-1">{stat.value}</p>
                <p className="text-xs text-muted-foreground">{stat.label}</p>
              </Card>
            </motion.div>
          ))}
        </div>

        {/* Farm Details */}
        <div>
          <h2 className="text-xl font-bold mb-4">Farm Details</h2>
          <Card className="p-6 space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="bg-primary/10 p-2 rounded-xl">
                  <MapPin className="h-5 w-5 text-primary" />
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Farm Size</p>
                  <p className="font-bold">{farmerData.farmSize}</p>
                </div>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="bg-secondary/10 p-2 rounded-xl">
                  <Calendar className="h-5 w-5 text-secondary" />
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Experience</p>
                  <p className="font-bold">{farmerData.experience}</p>
                </div>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="bg-accent/10 p-2 rounded-xl">
                  <Sprout className="h-5 w-5 text-accent" />
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Crops</p>
                  <p className="font-bold">{farmerData.crops.join(", ")}</p>
                </div>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="bg-chart-4/10 p-2 rounded-xl">
                  <User className="h-5 w-5 text-chart-4" />
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Member Since</p>
                  <p className="font-bold">{farmerData.joinDate}</p>
                </div>
              </div>
            </div>
          </Card>
        </div>

        {/* Experience Level */}
        <Card className="p-6 bg-gradient-to-br from-primary/5 to-secondary/5">
          <div className="flex items-center gap-3 mb-3">
            <Award className="h-6 w-6 text-primary" />
            <h3 className="font-bold">Experience Level</h3>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex-1 bg-gray-200 rounded-full h-3 overflow-hidden">
              <div
                className="bg-gradient-to-r from-primary to-secondary h-full rounded-full"
                style={{ width: "75%" }}
              />
            </div>
            <span className="text-sm font-bold text-primary">Expert</span>
          </div>
        </Card>

        {/* Quick Settings */}
        <div>
          <h2 className="text-xl font-bold mb-4">Quick Settings</h2>
          <div className="space-y-3">
            <Card
              className="p-4 hover:shadow-lg transition-shadow cursor-pointer"
              onClick={() => onNavigate("settings")}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="bg-primary/10 p-2 rounded-xl">
                    <Settings className="h-5 w-5 text-primary" />
                  </div>
                  <span className="font-medium">App Settings</span>
                </div>
                <span className="text-muted-foreground">→</span>
              </div>
            </Card>

            <Card className="p-4 hover:shadow-lg transition-shadow cursor-pointer">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="bg-secondary/10 p-2 rounded-xl">
                    <User className="h-5 w-5 text-secondary" />
                  </div>
                  <span className="font-medium">Edit Profile</span>
                </div>
                <span className="text-muted-foreground">→</span>
              </div>
            </Card>
          </div>
        </div>

        {/* Logout */}
        <Button variant="outline" className="w-full border-destructive text-destructive hover:bg-destructive/10">
          Logout
        </Button>
      </div>
    </div>
  );
}
