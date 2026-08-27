import { FORMATIONS } from "../data/formations";
import FieldSlot from "./FieldSlot";

/**
 * @param {{
 *   formation: string,
 *   slotAssignments: Record<string, object|null>,
 *   onSlotClick: (slotId: string, position: string) => void,
 *   captainId: number | null,
 *   viewMode?: boolean,
 * }} props
 */
export default function FootballField({ formation, slotAssignments, onSlotClick, captainId, viewMode = false }) {
  const slots = FORMATIONS[formation]?.slots || FORMATIONS["4-3-3"].slots;

  return (
    <div className="relative w-full" style={{ aspectRatio: "68/105" }}>
      {/* SVG campo */}
      <svg
        viewBox="0 0 680 1050"
        className="absolute inset-0 w-full h-full"
        preserveAspectRatio="none"
      >
        {/* Fundo verde */}
        <rect width="680" height="1050" fill="#1a7a3a" />

        {/* Listras horizontais do campo */}
        {[0,1,2,3,4,5,6].map((i) => (
          i % 2 === 0 ? null : <rect key={i} x="0" y={i * 150} width="680" height="150" fill="#1e8840" />
        ))}

        {/* Borda do campo */}
        <rect x="20" y="20" width="640" height="1010" fill="none" stroke="white" strokeWidth="3" />

        {/* Linha do meio-campo */}
        <line x1="20" y1="525" x2="660" y2="525" stroke="white" strokeWidth="3" />

        {/* Círculo central */}
        <circle cx="340" cy="525" r="91.5" fill="none" stroke="white" strokeWidth="3" />
        <circle cx="340" cy="525" r="5" fill="white" />

        {/* Grande área lado GK (parte de baixo - y grande) */}
        <rect x="170" y="897" width="340" height="133" fill="none" stroke="white" strokeWidth="3" />
        {/* Pequena área lado GK */}
        <rect x="255" y="951" width="170" height="79" fill="none" stroke="white" strokeWidth="3" />
        {/* Ponto pênalti GK */}
        <circle cx="340" cy="918" r="5" fill="white" />

        {/* Grande área lado ataque (parte de cima - y pequeno) */}
        <rect x="170" y="20" width="340" height="133" fill="none" stroke="white" strokeWidth="3" />
        {/* Pequena área lado ataque */}
        <rect x="255" y="20" width="170" height="79" fill="none" stroke="white" strokeWidth="3" />
        {/* Ponto pênalti ataque */}
        <circle cx="340" cy="132" r="5" fill="white" />

        {/* Arcos de escanteio */}
        <path d="M 20 44 A 24 24 0 0 0 44 20" fill="none" stroke="white" strokeWidth="2" />
        <path d="M 636 20 A 24 24 0 0 0 660 44" fill="none" stroke="white" strokeWidth="2" />
        <path d="M 20 1006 A 24 24 0 0 1 44 1030" fill="none" stroke="white" strokeWidth="2" />
        <path d="M 636 1030 A 24 24 0 0 1 660 1006" fill="none" stroke="white" strokeWidth="2" />
      </svg>

      {/* Slots dos jogadores */}
      {slots.map((slot) => (
        <div
          key={slot.id}
          className="absolute"
          style={{
            left: `${slot.x}%`,
            top: `${slot.y}%`,
            transform: "translate(-50%, -50%)",
          }}
        >
          <FieldSlot
            slotId={slot.id}
            position={slot.position}
            player={slotAssignments[slot.id] || null}
            isCaptain={!!(slotAssignments[slot.id] && slotAssignments[slot.id].id === captainId)}
            viewMode={viewMode}
            onClick={() => onSlotClick(slot.id, slot.position)}
          />
        </div>
      ))}
    </div>
  );
}
