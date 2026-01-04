# Test Script - AI Course Scheduling System
# This script demonstrates the system functionality

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all modules can be imported"""
    try:
        from models import Course, Laboratory, Lecturer, TimeSlot, ScheduledClass, Schedule, CourseType
        from constraints import HardConstraints
        from soft_constraints import SoftConstraints
        from csp_solver import CSPSolver
        from schedule_generator import ScheduleGenerator
        print("✅ All modules imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_data_models():
    """Test data model creation"""
    try:
        from models import Course, Laboratory, Lecturer, TimeSlot, CourseType
        import datetime
        
        # Test TimeSlot creation
        time_slot = TimeSlot(
            day="Monday",
            start_time=datetime.time(9, 0),
            end_time=datetime.time(11, 0),
            slot_id="test_slot"
        )
        
        # Test Laboratory creation
        lab = Laboratory(
            lab_id="test_lab",
            name="Test Lab",
            capacity=25,
            equipment=["Computer", "Projector"],
            lab_type="computer"
        )
        
        # Test Lecturer creation
        lecturer = Lecturer(
            lecturer_id="test_lecturer",
            name="Test Lecturer",
            department="Computer Science",
            preferred_times=[time_slot],
            unavailable_times=[],
            max_courses_per_day=4
        )
        
        # Test Course creation
        course = Course(
            course_id="test_course",
            name="Test Course",
            course_type=CourseType.PRACTICAL,
            credit_hours=3,
            duration_weeks=16,
            required_equipment=["Computer"],
            preferred_laboratory_types=["computer"],
            assigned_lecturer=lecturer,
            max_students=20
        )
        
        print("✅ Data models created successfully")
        return True
    except Exception as e:
        print(f"❌ Data model error: {e}")
        return False

def test_hard_constraints():
    """Test hard constraints validation"""
    try:
        from models import Course, Laboratory, Lecturer, TimeSlot, ScheduledClass, Schedule, CourseType
        from constraints import HardConstraints
        import datetime
        
        # Create test data
        time_slot = TimeSlot("Monday", datetime.time(9, 0), datetime.time(11, 0), "slot1")
        lab = Laboratory("lab1", "Lab 1", 25, ["Computer"], "computer")
        lecturer = Lecturer("lec1", "Lecturer 1", "CS", [time_slot], [], 4)
        course = Course("course1", "Course 1", CourseType.LECTURE, 2, 16, [], ["general"], lecturer, 25)
        
        # Create valid schedule
        scheduled_class = ScheduledClass(course, lab, time_slot, 1)
        schedule = Schedule([scheduled_class], [])
        
        # Test validation
        operating_hours = {"Monday": (datetime.time(8, 0), datetime.time(18, 0))}
        is_valid, violations = HardConstraints.validate_all_hard_constraints(schedule, operating_hours, 1)
        
        if is_valid:
            print("✅ Hard constraints validation working")
            return True
        else:
            print(f"❌ Hard constraints validation failed: {violations}")
            return False
    except Exception as e:
        print(f"❌ Hard constraints error: {e}")
        return False

def test_soft_constraints():
    """Test soft constraints evaluation"""
    try:
        from models import Course, Laboratory, Lecturer, TimeSlot, ScheduledClass, Schedule, CourseType
        from soft_constraints import SoftConstraints
        import datetime
        
        # Create test data
        time_slot = TimeSlot("Monday", datetime.time(9, 0), datetime.time(11, 0), "slot1")
        lab = Laboratory("lab1", "Lab 1", 25, ["Computer"], "computer")
        lecturer = Lecturer("lec1", "Lecturer 1", "CS", [time_slot], [], 4)
        course = Course("course1", "Course 1", CourseType.LECTURE, 2, 16, [], ["general"], lecturer, 25)
        
        # Create schedule
        scheduled_class = ScheduledClass(course, lab, time_slot, 1)
        schedule = Schedule([scheduled_class], [])
        
        # Test soft constraints
        score = SoftConstraints.lecturer_time_preference_score(schedule)
        if 0 <= score <= 1:
            print("✅ Soft constraints evaluation working")
            return True
        else:
            print(f"❌ Invalid soft constraint score: {score}")
            return False
    except Exception as e:
        print(f"❌ Soft constraints error: {e}")
        return False

def test_schedule_generator():
    """Test schedule generator setup"""
    try:
        from schedule_generator import ScheduleGenerator
        
        generator = ScheduleGenerator()
        generator.setup_default_data()
        
        if (len(generator.courses) == 10 and 
            len(generator.laboratories) == 5 and 
            len(generator.lecturers) == 5 and 
            len(generator.time_slots) == 25):
            print("✅ Schedule generator setup successful")
            return True
        else:
            print(f"❌ Incorrect data counts: courses={len(generator.courses)}, labs={len(generator.laboratories)}, lecturers={len(generator.lecturers)}, slots={len(generator.time_slots)}")
            return False
    except Exception as e:
        print(f"❌ Schedule generator error: {e}")
        return False

def main():
    """Run all tests"""
    print("AI Course Scheduling System - Test Suite")
    print("=" * 50)
    
    tests = [
        ("Module Imports", test_imports),
        ("Data Models", test_data_models),
        ("Hard Constraints", test_hard_constraints),
        ("Soft Constraints", test_soft_constraints),
        ("Schedule Generator", test_schedule_generator)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\nTesting {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} failed")
    
    print(f"\n{'=' * 50}")
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready to use.")
        print("\nTo run the system:")
        print("1. Web Interface: python web_app.py")
        print("2. Command Line: python main.py")
        print("3. Interactive: python main.py --interactive")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    main()
