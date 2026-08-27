export const FORMATIONS = {
  "4-3-3": {
    label: "4-3-3",
    required: { GK: 1, DEF: 4, MID: 3, FWD: 3 },
    slots: [
      { id: "GK-1",  position: "GK",  x: 50, y: 88 },
      { id: "DEF-1", position: "DEF", x: 15, y: 70 },
      { id: "DEF-2", position: "DEF", x: 35, y: 70 },
      { id: "DEF-3", position: "DEF", x: 65, y: 70 },
      { id: "DEF-4", position: "DEF", x: 85, y: 70 },
      { id: "MID-1", position: "MID", x: 22, y: 48 },
      { id: "MID-2", position: "MID", x: 50, y: 46 },
      { id: "MID-3", position: "MID", x: 78, y: 48 },
      { id: "FWD-1", position: "FWD", x: 18, y: 20 },
      { id: "FWD-2", position: "FWD", x: 50, y: 16 },
      { id: "FWD-3", position: "FWD", x: 82, y: 20 },
    ],
  },
  "4-4-2": {
    label: "4-4-2",
    required: { GK: 1, DEF: 4, MID: 4, FWD: 2 },
    slots: [
      { id: "GK-1",  position: "GK",  x: 50, y: 88 },
      { id: "DEF-1", position: "DEF", x: 15, y: 70 },
      { id: "DEF-2", position: "DEF", x: 35, y: 70 },
      { id: "DEF-3", position: "DEF", x: 65, y: 70 },
      { id: "DEF-4", position: "DEF", x: 85, y: 70 },
      { id: "MID-1", position: "MID", x: 15, y: 48 },
      { id: "MID-2", position: "MID", x: 38, y: 48 },
      { id: "MID-3", position: "MID", x: 62, y: 48 },
      { id: "MID-4", position: "MID", x: 85, y: 48 },
      { id: "FWD-1", position: "FWD", x: 35, y: 18 },
      { id: "FWD-2", position: "FWD", x: 65, y: 18 },
    ],
  },
  "3-5-2": {
    label: "3-5-2",
    required: { GK: 1, DEF: 3, MID: 5, FWD: 2 },
    slots: [
      { id: "GK-1",  position: "GK",  x: 50, y: 88 },
      { id: "DEF-1", position: "DEF", x: 25, y: 70 },
      { id: "DEF-2", position: "DEF", x: 50, y: 70 },
      { id: "DEF-3", position: "DEF", x: 75, y: 70 },
      { id: "MID-1", position: "MID", x: 10, y: 50 },
      { id: "MID-2", position: "MID", x: 30, y: 48 },
      { id: "MID-3", position: "MID", x: 50, y: 46 },
      { id: "MID-4", position: "MID", x: 70, y: 48 },
      { id: "MID-5", position: "MID", x: 90, y: 50 },
      { id: "FWD-1", position: "FWD", x: 35, y: 18 },
      { id: "FWD-2", position: "FWD", x: 65, y: 18 },
    ],
  },
};

export const DEFAULT_FORMATION = "4-3-3";
export const FORMATION_OPTIONS = Object.keys(FORMATIONS);
