import { useState } from "react";
import { Login } from "./screens/Login";
import { Signup } from "./screens/Signup";
import { Onboarding } from "./screens/Onboarding";
import { Home } from "./screens/Home";
import { Weather } from "./screens/Weather";
import { Scanner } from "./screens/Scanner";
import { Schemes } from "./screens/Schemes";
import { Profile } from "./screens/Profile";
import { Settings } from "./screens/Settings";
import { BottomNav } from "./components/BottomNav";
import { ChatBot } from "./components/ChatBot";

export default function App() {
  const [currentScreen, setCurrentScreen] = useState<string>("home");

  const handleNavigate = (screen: string) => {
    setCurrentScreen(screen);
  };

  const renderScreen = () => {
    switch (currentScreen) {
      case "login":
        return <Login onNavigate={handleNavigate} />;
      case "signup":
        return <Signup onNavigate={handleNavigate} />;
      case "onboarding":
        return <Onboarding onComplete={() => handleNavigate("home")} />;
      case "home":
        return <Home onNavigate={handleNavigate} />;
      case "weather":
        return <Weather />;
      case "scanner":
        return <Scanner />;
      case "schemes":
        return <Schemes />;
      case "profile":
        return <Profile onNavigate={handleNavigate} />;
      case "settings":
        return <Settings />;
      default:
        return <Home onNavigate={handleNavigate} />;
    }
  };

  const showBottomNav = ![
    "login",
    "signup",
    "onboarding",
    "settings",
  ].includes(currentScreen);

  const showChatBot = !["login", "signup", "onboarding"].includes(
    currentScreen
  );

  return (
    <div className="min-h-screen bg-background">
      {renderScreen()}
      {showBottomNav && (
        <BottomNav active={currentScreen} onNavigate={handleNavigate} />
      )}
      {showChatBot && <ChatBot />}
    </div>
  );
}
