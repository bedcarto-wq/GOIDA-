from utils import get_portable_dir, ensure_dir
from pathlib import Path
import json
from typing import Dict, Any

class FFlagsEditor:
    def __init__(self, config_manager):
        self.config_manager = config_manager

    def apply_fflags(self) -> Path:
        """
        Applies specific feature flags by saving them to a dedicated JSON file.

        The file is saved at: get_portable_dir() / 'sober' / 'config' / 'ClientAppSettings.json'
        """
        # 1. Retrieve necessary values from ConfigManager
        fps_limit = self.config_manager.get('fps_limit')
        vulkan_enabled = self.config_manager.get('vulkan_enabled')

        # 2. Construct the flags dictionary
        fflags_data: Dict[str, Any] = {
            "DFIntTaskSchedulerTargetFps": fps_limit,
            "FFlagDebugDisableTelemetryV2Event": True,
            "FFlagDebugGraphicsPreferVulkan": vulkan_enabled
        }

        # 3. Determine the save path
        sober_dir = Path(get_portable_dir()) / 'sober' / 'config'
        ensure_dir(sober_dir)
        output_path = sober_dir / 'ClientAppSettings.json'

        # 4. Save the data
        try:
            with open(output_path, 'w') as f:
                json.dump(fflags_data, f, indent=4)
            print(f"Successfully applied feature flags to: {output_path}")
            return output_path
        except Exception as e:
            print(f"Error saving feature flags to {output_path}: {e}")
            return Path()

# Example usage (optional, for testing):
# if __name__ == '__main__':
#     # Mocking utils and ConfigManager for testing
#     # Assuming utils.py exists and provides get_portable_dir and ensure_dir
#     # And assuming ConfigManager is initialized correctly.
#     print("FFlagsEditor setup complete.")
