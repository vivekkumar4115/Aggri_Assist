import { useState } from "react";
import { Card } from "../components/ui/Card";
import {
  Bell,
  Wifi,
  Globe,
  Shield,
  Download,
  ChevronRight,
} from "lucide-react";
import { motion } from "motion/react";

export function Settings() {
  const [notifications, setNotifications] = useState(true);
  const [offlineMode, setOfflineMode] = useState(false);

  const settingsSections = [
    {
      title: "General",
      items: [
        {
          icon: Bell,
          label: "Notifications",
          type: "toggle" as const,
          value: notifications,
          onChange: setNotifications,
        },
        {
          icon: Wifi,
          label: "Offline Mode",
          type: "toggle" as const,
          value: offlineMode,
          onChange: setOfflineMode,
        },
        {
          icon: Globe,
          label: "Language",
          type: "select" as const,
          value: "English",
          options: ["English", "Hindi", "Marathi", "Tamil"],
        },
      ],
    },
    {
      title: "Privacy & Security",
      items: [
        {
          icon: Shield,
          label: "Privacy Settings",
          type: "link" as const,
        },
        {
          icon: Download,
          label: "Export Data",
          type: "link" as const,
        },
      ],
    },
  ];

  return (
    <div className="min-h-screen bg-background pb-24">
      {/* Header */}
      <div className="bg-gradient-to-br from-primary to-secondary p-6 rounded-b-3xl shadow-xl">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h1 className="text-white text-3xl font-bold mb-2">Settings</h1>
          <p className="text-white/80">Customize your experience</p>
        </motion.div>
      </div>

      <div className="p-6 space-y-6">
        {settingsSections.map((section) => (
          <div key={section.title}>
            <h2 className="text-lg font-bold mb-3">{section.title}</h2>
            <Card className="overflow-hidden">
              {section.items.map((item, itemIndex) => (
                <div
                  key={item.label}
                  className={`p-4 ${
                    itemIndex < section.items.length - 1
                      ? "border-b border-border"
                      : ""
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="bg-primary/10 p-2 rounded-xl">
                        <item.icon className="h-5 w-5 text-primary" />
                      </div>
                      <div>
                        <p className="font-medium">{item.label}</p>
                        {item.type === "select" && (
                          <p className="text-sm text-muted-foreground">
                            {item.value}
                          </p>
                        )}
                      </div>
                    </div>

                    {item.type === "toggle" && (
                      <button
                        onClick={() => item.onChange && item.onChange(!item.value)}
                        className={`relative w-12 h-6 rounded-full transition-colors ${
                          item.value ? "bg-primary" : "bg-gray-300"
                        }`}
                      >
                        <motion.div
                          className="absolute top-1 w-4 h-4 bg-white rounded-full"
                          animate={{ left: item.value ? 28 : 4 }}
                          transition={{ type: "spring", stiffness: 500 }}
                        />
                      </button>
                    )}

                    {item.type === "link" && (
                      <ChevronRight className="h-5 w-5 text-muted-foreground" />
                    )}

                    {item.type === "select" && (
                      <ChevronRight className="h-5 w-5 text-muted-foreground" />
                    )}
                  </div>
                </div>
              ))}
            </Card>
          </div>
        ))}

        {/* App Info */}
        <Card className="p-6 bg-muted/30">
          <div className="text-center">
            <p className="text-sm text-muted-foreground mb-1">Version</p>
            <p className="font-bold">1.0.0</p>
            <p className="text-sm text-muted-foreground mt-4">
              AgriAssist © 2026
            </p>
          </div>
        </Card>
      </div>
    </div>
  );
}
