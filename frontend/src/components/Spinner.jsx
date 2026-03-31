/**
 * @param {{ size?: "sm" | "md" | "lg" }} props
 */
export default function Spinner({ size = "md" }) {
  const sizeClasses = {
    sm: "w-4 h-4 border-2",
    md: "w-8 h-8 border-4",
    lg: "w-12 h-12 border-4",
  };

  return (
    <div className="flex items-center justify-center">
      <div
        className={`${sizeClasses[size]} rounded-full border-slate-600 border-t-primary animate-spin`}
      />
    </div>
  );
}
