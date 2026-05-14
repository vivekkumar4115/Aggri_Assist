import { motion } from "motion/react";

interface CardProps {
  children: React.ReactNode;
  className?: string;
  gradient?: boolean;
  hover?: boolean;
  onClick?: () => void;
}

export function Card({
  children,
  className = "",
  gradient = false,
  hover = false,
  onClick,
}: CardProps) {
  const baseStyles =
    "rounded-3xl bg-card shadow-lg backdrop-blur-sm border border-border/50";
  const gradientStyles = gradient
    ? "bg-gradient-to-br from-white/90 to-white/70"
    : "";
  const hoverStyles = hover
    ? "hover:shadow-xl hover:-translate-y-1 transition-all duration-300 cursor-pointer"
    : "";

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className={`${baseStyles} ${gradientStyles} ${hoverStyles} ${className}`}
      onClick={onClick}
    >
      {children}
    </motion.div>
  );
}

export function GlassCard({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={`rounded-3xl bg-white/60 backdrop-blur-xl border border-white/40 shadow-2xl ${className}`}
    >
      {children}
    </motion.div>
  );
}
