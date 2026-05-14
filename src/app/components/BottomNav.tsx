import { Home, CloudRain, Camera, Award, User } from "lucide-react";
import { motion } from "motion/react";

interface BottomNavProps {
  active: string;
  onNavigate: (screen: string) => void;
}

export function BottomNav({ active, onNavigate }: BottomNavProps) {
  const navItems = [
    { id: "home", icon: Home, label: "Home" },
    { id: "weather", icon: CloudRain, label: "Weather" },
    { id: "scanner", icon: Camera, label: "Scanner" },
    { id: "schemes", icon: Award, label: "Schemes" },
    { id: "profile", icon: User, label: "Profile" },
  ];

  return (
    <div className="fixed bottom-0 left-0 right-0 bg-white/80 backdrop-blur-xl border-t border-border/50 shadow-2xl z-50">
      <div className="max-w-md mx-auto flex justify-around items-center px-4 py-3">
        {navItems.map((item) => {
          const isActive = active === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onNavigate(item.id)}
              className="flex flex-col items-center gap-1 relative py-2 px-4 min-w-[60px]"
            >
              <motion.div
                animate={{
                  scale: isActive ? 1.1 : 1,
                  color: isActive ? "#2E7D32" : "#6B7280",
                }}
                transition={{ duration: 0.2 }}
              >
                <item.icon className="h-6 w-6" />
              </motion.div>
              <span
                className={`text-xs ${isActive ? "text-primary font-medium" : "text-muted-foreground"}`}
              >
                {item.label}
              </span>
              {isActive && (
                <motion.div
                  layoutId="activeIndicator"
                  className="absolute -bottom-1 left-1/2 -translate-x-1/2 w-1 h-1 rounded-full bg-primary"
                />
              )}
            </button>
          );
        })}
      </div>
    </div>
  );
}
