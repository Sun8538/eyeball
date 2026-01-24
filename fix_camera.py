"""
Camera Diagnostic and Fix Tool
Helps diagnose and resolve camera access issues
"""

import cv2
import sys
import time

print("=" * 70)
print("CAMERA DIAGNOSTIC TOOL")
print("=" * 70)
print()

def test_camera(camera_id=0):
    """Test camera access"""
    print(f"🔍 Testing Camera ID: {camera_id}")
    print("-" * 70)
    
    try:
        # Try to open camera
        print("   Attempting to open camera...")
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            print("   ❌ Failed to open camera")
            return False
        
        print("   ✅ Camera opened successfully")
        
        # Try different backends
        print("   Testing with DirectShow backend...")
        cap.release()
        cap = cv2.VideoCapture(camera_id, cv2.CAP_DSHOW)
        
        if not cap.isOpened():
            print("   ❌ DirectShow backend failed")
            return False
        
        print("   ✅ DirectShow backend works")
        
        # Try to read a frame
        print("   Attempting to read frame...")
        ret, frame = cap.read()
        
        if not ret or frame is None:
            print("   ❌ Failed to read frame")
            cap.release()
            return False
        
        print(f"   ✅ Frame captured successfully! Size: {frame.shape}")
        
        # Display frame briefly
        print("   📸 Showing camera preview for 2 seconds...")
        cv2.imshow("Camera Test", frame)
        cv2.waitKey(2000)
        cv2.destroyAllWindows()
        
        cap.release()
        print("   ✅ Camera test PASSED!")
        return True
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def check_camera_permissions():
    """Check Windows camera permissions"""
    print("\n📋 Camera Permission Checklist:")
    print("-" * 70)
    print("Windows Camera Privacy Settings:")
    print("1. Press Windows + I to open Settings")
    print("2. Go to: Privacy & Security > Camera")
    print("3. Ensure 'Camera access' is ON")
    print("4. Ensure 'Let apps access your camera' is ON")
    print("5. Ensure 'Let desktop apps access your camera' is ON")
    print()

def check_other_apps():
    """Check for other apps using camera"""
    print("\n🔍 Common Apps That May Use Camera:")
    print("-" * 70)
    print("Close these apps if running:")
    print("- Zoom, Teams, Skype, Discord")
    print("- OBS, Streamlabs, XSplit")
    print("- Camera app (Windows built-in)")
    print("- Any video conferencing software")
    print("- Previous instances of this program")
    print()

def suggest_fixes():
    """Suggest fixes for common issues"""
    print("\n🔧 TROUBLESHOOTING STEPS:")
    print("=" * 70)
    print()
    print("STEP 1: Close Other Applications")
    print("   - Close ALL video conferencing apps (Zoom, Teams, etc.)")
    print("   - Close Windows Camera app")
    print("   - Close any video recording software")
    print()
    print("STEP 2: Check Windows Camera Settings")
    print("   - Press Windows + I")
    print("   - Go to Privacy & Security > Camera")
    print("   - Turn ON 'Camera access'")
    print("   - Turn ON 'Let apps access your camera'")
    print("   - Turn ON 'Let desktop apps access your camera'")
    print()
    print("STEP 3: Test with Windows Camera App")
    print("   - Open Windows Camera app (search 'Camera' in Start menu)")
    print("   - If it works, then permissions are OK")
    print("   - Close Camera app and try this program again")
    print()
    print("STEP 4: Restart Camera Service (if needed)")
    print("   - Open Command Prompt as Administrator")
    print("   - Run: net stop \"Windows Camera Frame Server\"")
    print("   - Run: net start \"Windows Camera Frame Server\"")
    print()
    print("STEP 5: Check Device Manager")
    print("   - Press Windows + X > Device Manager")
    print("   - Expand 'Cameras' or 'Imaging devices'")
    print("   - Right-click your camera > Update driver")
    print()
    print("STEP 6: Try Different Camera ID")
    print("   - If you have multiple cameras, try camera ID 1, 2, etc.")
    print("   - Edit config.py and change CAMERA_ID = 0 to CAMERA_ID = 1")
    print()

# Main execution
print("\n🚀 Starting Camera Diagnostics...")
print()

# Test default camera
success = test_camera(0)

if not success:
    print("\n" + "=" * 70)
    print("❌ CAMERA TEST FAILED")
    print("=" * 70)
    
    check_camera_permissions()
    check_other_apps()
    suggest_fixes()
    
    print("\n" + "=" * 70)
    print("QUICK FIX ATTEMPTS:")
    print("=" * 70)
    print()
    
    # Try other camera IDs
    print("🔍 Trying alternative camera IDs...")
    for camera_id in [1, 2]:
        print(f"\nTrying Camera ID {camera_id}...")
        if test_camera(camera_id):
            print(f"\n✅ SUCCESS! Camera ID {camera_id} works!")
            print(f"\nTo use this camera, edit config.py:")
            print(f"Change: CAMERA_ID = 0")
            print(f"To:     CAMERA_ID = {camera_id}")
            sys.exit(0)
    
    print("\n" + "=" * 70)
    print("❌ NO WORKING CAMERA FOUND")
    print("=" * 70)
    print("\nPlease follow the troubleshooting steps above.")
    print("Most common fix: Close all apps using the camera.")
    sys.exit(1)

else:
    print("\n" + "=" * 70)
    print("✅ CAMERA TEST PASSED!")
    print("=" * 70)
    print("\nYour camera is working correctly.")
    print("You can now run: python smart_eye_control.py")
    print()
    sys.exit(0)
