import { FORMATION_OPTIONS } from "../data/formations";

/**
 * @param {{ formation: string, onChange: (f: string) => void, disabled?: boolean }} props
 */
export default function FormationPicker({ formation, onChange, disabled = false }) {
  return (
    <div className="flex items-center gap-2 flex-wrap">
      <span className="text-slate-400 text-sm font-medium mr-1">Formação:</span>
      {FORMATION_OPTIONS.map((f) => (
        <button
          key={f}
          onClick={() => !disabled && onChange(f)}
          disabled={disabled}
          className={`
            px-4 py-1.5 rounded-full text-sm font-semibold border transition-all duration-150
            ${formation === f
              ? "bg-green-600 border-green-600 text-white shadow-md shadow-green-600/20"
              : "bg-slate-700 border-slate-600 text-slate-300 hover:bg-slate-600 hover:text-white"
            }
            ${disabled ? "opacity-50 cursor-not-allowed" : "cursor-pointer"}
          `}
        >
          {f}
        </button>
      ))}
    </div>
  );
}
