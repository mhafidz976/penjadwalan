#!/usr/bin/env python3
"""
AI Course Scheduling System
Main application entry point
"""

from schedule_generator import ScheduleGenerator
import sys

def main():
    """Main application function"""
    print("AI Course Scheduling System")
    print("=" * 50)
    
    # Initialize the schedule generator
    generator = ScheduleGenerator()
    
    # Setup default data
    print("Setting up default data...")
    generator.setup_default_data()
    
    print(f"Loaded {len(generator.courses)} courses")
    print(f"Loaded {len(generator.laboratories)} laboratories")
    print(f"Loaded {len(generator.lecturers)} lecturers")
    print(f"Loaded {len(generator.time_slots)} time slots")
    
    # Generate schedule
    print("\nGenerating optimal schedule...")
    print("This may take a moment as the AI searches for the best solution...")
    
    best_schedule, all_schedules = generator.generate_schedule(max_solutions=5)
    
    if best_schedule is None:
        print("\n❌ No valid schedule found!")
        print("This could be due to:")
        print("- Conflicting constraints")
        print("- Insufficient resources")
        print("- Incompatible time requirements")
        return
    
    print(f"\n✅ Schedule generated successfully!")
    print(f"Found {len(all_schedules)} valid schedules")
    print(f"Best schedule quality score: {best_schedule.quality_score:.3f}")
    
    # Validate the schedule
    is_valid, violations = generator.validate_schedule(best_schedule)
    
    if is_valid:
        print("✅ Schedule passes all hard constraints validation")
    else:
        print("⚠️  Schedule has constraint violations:")
        for violation in violations:
            print(f"  - {violation}")
    
    # Analyze quality
    quality_analysis = generator.analyze_schedule_quality(best_schedule)
    print(f"\n📊 Quality Analysis:")
    print(f"Overall Score: {quality_analysis['overall_score']:.3f}")
    print("Individual Scores:")
    for metric, score in quality_analysis['individual_scores'].items():
        print(f"  {metric}: {score:.3f}")
    
    # Print schedule summary
    generator.print_schedule_summary(best_schedule)
    
    # Export schedule
    generator.export_schedule_to_json(best_schedule, "optimal_schedule.json")
    print(f"\n💾 Schedule exported to 'optimal_schedule.json'")
    
    # Show alternative schedules if available
    if len(all_schedules) > 1:
        print(f"\n📋 Alternative Schedules (Top {min(3, len(all_schedules))}):")
        for i, alt_schedule in enumerate(all_schedules[1:4], 1):
            print(f"  {i}. Quality Score: {alt_schedule.quality_score:.3f}")
        
        # Export top 3 schedules
        for i, schedule in enumerate(all_schedules[:3], 1):
            filename = f"schedule_option_{i}.json"
            generator.export_schedule_to_json(schedule, filename)
            print(f"   Exported to '{filename}'")

def interactive_mode():
    """Interactive mode for custom scheduling"""
    print("\n🎯 Interactive Mode")
    print("-" * 30)
    
    generator = ScheduleGenerator()
    generator.setup_default_data()
    
    while True:
        print("\nOptions:")
        print("1. Generate new schedule")
        print("2. Validate existing schedule")
        print("3. View schedule statistics")
        print("4. Export schedule")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            print("\nGenerating new schedule...")
            best_schedule, all_schedules = generator.generate_schedule(max_solutions=3)
            
            if best_schedule:
                generator.print_schedule_summary(best_schedule)
                generator.export_schedule_to_json(best_schedule, "interactive_schedule.json")
                print("Schedule saved as 'interactive_schedule.json'")
            else:
                print("No valid schedule found!")
        
        elif choice == '2':
            schedule = generator.import_schedule_from_json("interactive_schedule.json")
            if schedule:
                is_valid, violations = generator.validate_schedule(schedule)
                if is_valid:
                    print("✅ Schedule is valid!")
                else:
                    print("❌ Schedule violations:")
                    for v in violations:
                        print(f"  - {v}")
            else:
                print("No schedule file found!")
        
        elif choice == '3':
            schedule = generator.import_schedule_from_json("interactive_schedule.json")
            if schedule:
                quality = generator.analyze_schedule_quality(schedule)
                print(f"Overall Quality: {quality['overall_score']:.3f}")
                for metric, score in quality['individual_scores'].items():
                    print(f"{metric}: {score:.3f}")
            else:
                print("No schedule file found!")
        
        elif choice == '4':
            schedule = generator.import_schedule_from_json("interactive_schedule.json")
            if schedule:
                filename = input("Enter filename (default: export_schedule.json): ").strip()
                if not filename:
                    filename = "export_schedule.json"
                generator.export_schedule_to_json(schedule, filename)
                print(f"Schedule exported to '{filename}'")
            else:
                print("No schedule file found!")
        
        elif choice == '5':
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice! Please try again.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive_mode()
    else:
        main()
