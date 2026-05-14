import { useState } from "react";
import { Button } from "../components/ui/Button";
import { Bot, CloudRain, Camera, ChevronRight } from "lucide-react";
import { motion, AnimatePresence } from "motion/react";

interface OnboardingProps {
  onComplete: () => void;
}

export function Onboarding({ onComplete }: OnboardingProps) {
  const [currentStep, setCurrentStep] = useState(0);

  const steps = [
    {
      icon: Bot,
      title: "AI Farming Assistant",
      description:
        "Get personalized farming advice powered by advanced AI. Chat in English or Hindi for instant answers.",
      gradient: "from-primary to-secondary",
    },
    {
      icon: CloudRain,
      title: "Weather Insights",
      description:
        "Real-time weather forecasts and rainfall analytics to help you plan your farming activities effectively.",
      gradient: "from-accent to-primary",
    },
    {
      icon: Camera,
      title: "Crop Disease Scanner",
      description:
        "Detect crop diseases instantly with AI-powered image recognition. Get treatment recommendations on the spot.",
      gradient: "from-secondary to-accent",
    },
  ];

  const currentStepData = steps[currentStep];

  return (
    <div className="min-h-screen bg-gradient-to-br from-background to-muted flex flex-col">
      <div className="flex-1 flex flex-col items-center justify-center p-6">
        <AnimatePresence mode="wait">
          <motion.div
            key={currentStep}
            initial={{ opacity: 0, x: 50 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -50 }}
            transition={{ duration: 0.3 }}
            className="w-full max-w-md text-center"
          >
            <motion.div
              initial={{ scale: 0.8 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.2, duration: 0.3 }}
              className={`w-32 h-32 mx-auto mb-8 rounded-full bg-gradient-to-br ${currentStepData.gradient} flex items-center justify-center shadow-2xl`}
            >
              <currentStepData.icon className="h-16 w-16 text-white" />
            </motion.div>

            <h2 className="text-3xl font-bold mb-4">
              {currentStepData.title}
            </h2>
            <p className="text-lg text-muted-foreground mb-12">
              {currentStepData.description}
            </p>
          </motion.div>
        </AnimatePresence>

        {/* Progress Indicators */}
        <div className="flex gap-2 mb-8">
          {steps.map((_, index) => (
            <motion.div
              key={index}
              className={`h-2 rounded-full transition-all ${
                index === currentStep
                  ? "w-8 bg-primary"
                  : index < currentStep
                    ? "w-2 bg-primary/50"
                    : "w-2 bg-border"
              }`}
              animate={{ width: index === currentStep ? 32 : 8 }}
            />
          ))}
        </div>

        <div className="w-full max-w-md space-y-4">
          {currentStep < steps.length - 1 ? (
            <>
              <Button
                className="w-full"
                onClick={() => setCurrentStep(currentStep + 1)}
                icon={<ChevronRight className="h-5 w-5" />}
              >
                Next
              </Button>
              <Button
                variant="ghost"
                className="w-full"
                onClick={onComplete}
              >
                Skip
              </Button>
            </>
          ) : (
            <Button className="w-full" onClick={onComplete}>
              Get Started
            </Button>
          )}
        </div>
      </div>
    </div>
  );
}
