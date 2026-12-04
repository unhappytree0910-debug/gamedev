const key = "gamedev:sandbox:settings";

export function readSoundPreference() {
  try {
    const settings = JSON.parse(localStorage.getItem(key) ?? "null");
    return settings?.version !== 1 || settings.sound !== false;
  } catch {
    return true;
  }
}

export function saveSoundPreference(sound: boolean) {
  try {
    localStorage.setItem(key, JSON.stringify({ version: 1, sound }));
  } catch {
    // Restricted storage still allows changing the setting for the current session.
  }
}
