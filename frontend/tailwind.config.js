/** Palette: ink (background), panel, line, signal (evidence amber), ok, bad. */
module.exports = {
  content: ["./App.{js,jsx,ts,tsx}", "./src/**/*.{js,jsx,ts,tsx}"],
  presets: [require("nativewind/preset")],
  theme: {
    extend: {
      colors: {
        ink: "#0E1621",
        panel: "#152130",
        line: "#243447",
        mist: "#9FB1C4",
        signal: "#F5B544",
        ok: "#5FD3A0",
        bad: "#F26D6D",
        info: "#7DB4F5",
      },
    },
  },
  plugins: [],
};
