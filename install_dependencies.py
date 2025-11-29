# install_dependencies.py
"""
Smart Parking Management System - Dependency Installer
This script helps install optional dependencies for enhanced features.
"""

import subprocess
import sys
import os

def install_package(package):
    """Install a Python package using pip."""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return True
    except subprocess.CalledProcessError:
        return False

def check_package(package):
    """Check if a package is already installed."""
    try:
        __import__(package)
        return True
    except ImportError:
        return False

def main():
    """Main installation function."""
    print("Smart Parking Management System - Dependency Installer")
    print("=" * 60)
    
    # Define optional packages with their import names and descriptions
    packages = {
        'reportlab': {
            'install_name': 'reportlab',
            'import_name': 'reportlab',
            'description': 'PDF report generation',
            'required_for': 'PDF receipts and reports'
        },
        'pandas': {
            'install_name': 'pandas',
            'import_name': 'pandas',
            'description': 'Excel report generation',
            'required_for': 'Excel exports and data analysis'
        },
        'openpyxl': {
            'install_name': 'openpyxl',
            'import_name': 'openpyxl',
            'description': 'Excel file handling',
            'required_for': 'Excel report generation'
        },
        'psutil': {
            'install_name': 'psutil',
            'import_name': 'psutil',
            'description': 'System monitoring',
            'required_for': 'Admin dashboard system information'
        }
    }
    
    print("\\nChecking current installation status...")
    print("-" * 40)
    
    missing_packages = []
    
    for package_key, package_info in packages.items():
        if check_package(package_info['import_name']):
            print(f"[OK] {package_key}: Already installed")
        else:
            print(f"[X] {package_key}: Not installed ({package_info['required_for']})")
            missing_packages.append(package_info)
    
    if not missing_packages:
        print("\n[OK] All optional packages are already installed!")
        print("\\nYou can run the application with full functionality:")
        print("python main.py")
        return
    
    print(f"\\nFound {len(missing_packages)} missing packages.")
    
    # Ask user what to install
    print("\\nInstallation options:")
    print("1. Install all missing packages")
    print("2. Install packages individually")
    print("3. Continue without installing (basic functionality only)")
    print("4. Exit")
    
    try:
        choice = input("\\nEnter your choice (1-4): ").strip()
    except KeyboardInterrupt:
        print("\\n\\nInstallation cancelled.")
        return
    
    if choice == '1':
        # Install all packages
        print("\\nInstalling all missing packages...")
        success_count = 0
        
        for package_info in missing_packages:
            print(f"\\nInstalling {package_info['install_name']}...")
            if install_package(package_info['install_name']):
                print(f"[OK] Successfully installed {package_info['install_name']}")
                success_count += 1
            else:
                print(f"[X] Failed to install {package_info['install_name']}")
        
        print(f"\\nInstallation complete! {success_count}/{len(missing_packages)} packages installed successfully.")
        
    elif choice == '2':
        # Install packages individually
        for package_info in missing_packages:
            try:
                install_choice = input(f"\\nInstall {package_info['install_name']} ({package_info['description']})? [y/N]: ").strip().lower()
            except KeyboardInterrupt:
                print("\\n\\nInstallation cancelled.")
                return
                
            if install_choice in ['y', 'yes']:
                print(f"Installing {package_info['install_name']}...")
                if install_package(package_info['install_name']):
                    print(f"[OK] Successfully installed {package_info['install_name']}")
                else:
                    print(f"[X] Failed to install {package_info['install_name']}")
    
    elif choice == '3':
        print("\\nContinuing without optional packages.")
        print("Note: Some features will not be available:")
        for package_info in missing_packages:
            print(f"  - {package_info['required_for']}")
    
    elif choice == '4':
        print("\\nExiting installer.")
        return
    
    else:
        print("\\nInvalid choice. Exiting installer.")
        return
    
    print("\\n" + "=" * 60)
    print("Installation process completed!")
    print("\\nTo start the application, run:")
    print("python main.py")
    print("\\nFor help and documentation, see README.md")

if __name__ == "__main__":
    main()