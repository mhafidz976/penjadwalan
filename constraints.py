from typing import List, Dict, Tuple, Optional
from models import Course, Laboratory, Lecturer, TimeSlot, ScheduledClass, Schedule, CourseType
import datetime

class HardConstraints:
    """Validates all hard constraints for the scheduling problem"""
    
    @staticmethod
    def no_time_conflict(schedule: Schedule) -> bool:
        """
        Constraint 1: No Time Conflict
        Two or more courses must not be scheduled at the same time in the same laboratory.
        """
        lab_time_slots = {}
        
        for scheduled_class in schedule.scheduled_classes:
            key = (scheduled_class.laboratory.lab_id, scheduled_class.time_slot.slot_id)
            if key in lab_time_slots:
                return False  # Conflict found
            lab_time_slots[key] = scheduled_class
        
        return True
    
    @staticmethod
    def one_course_per_lab_per_timeslot(schedule: Schedule) -> bool:
        """
        Constraint 2: One Course per Laboratory per Time Slot
        Each laboratory can only be used by one course in a single time slot.
        """
        # This is essentially the same as no_time_conflict but more explicit
        return HardConstraints.no_time_conflict(schedule)
    
    @staticmethod
    def lecturer_availability(schedule: Schedule) -> bool:
        """
        Constraint 3: Lecturer Availability
        A lecturer cannot teach more than one course at the same time.
        """
        lecturer_time_slots = {}
        
        for scheduled_class in schedule.scheduled_classes:
            lecturer_id = scheduled_class.course.assigned_lecturer.lecturer_id
            time_slot_id = scheduled_class.time_slot.slot_id
            
            key = (lecturer_id, time_slot_id)
            if key in lecturer_time_slots:
                return False  # Lecturer has conflicting classes
            
            # Check if lecturer is available at this time
            if not scheduled_class.course.assigned_lecturer.is_available_at(scheduled_class.time_slot):
                return False
            
            lecturer_time_slots[key] = scheduled_class
        
        return True
    
    @staticmethod
    def operating_hours_constraint(schedule: Schedule, operating_hours: Dict[str, Tuple[datetime.time, datetime.time]]) -> bool:
        """
        Constraint 4: Operating Hours Constraint
        All schedules must be within the official laboratory operating hours.
        """
        for scheduled_class in schedule.scheduled_classes:
            day = scheduled_class.time_slot.day
            if day not in operating_hours:
                return False  # No operating hours defined for this day
            
            open_time, close_time = operating_hours[day]
            
            if (scheduled_class.time_slot.start_time < open_time or 
                scheduled_class.time_slot.end_time > close_time):
                return False
        
        return True
    
    @staticmethod
    def course_duration_constraint(schedule: Schedule) -> bool:
        """
        Constraint 5: Course Duration Constraint
        Each course must be scheduled according to its assigned duration.
        """
        course_sessions = {}
        
        # Count sessions per course
        for scheduled_class in schedule.scheduled_classes:
            course_id = scheduled_class.course.course_id
            if course_id not in course_sessions:
                course_sessions[course_id] = 0
            course_sessions[course_id] += 1
        
        # Check if each course has the required number of sessions
        for course_id, session_count in course_sessions.items():
            # Find the course
            course = None
            for scheduled_class in schedule.scheduled_classes:
                if scheduled_class.course.course_id == course_id:
                    course = scheduled_class.course
                    break
            
            if course:
                required_hours = course.get_required_duration_hours()
                # Assuming each session is 1 hour, adjust if needed
                if session_count != required_hours:
                    return False
        
        return True
    
    @staticmethod
    def course_assignment_completeness(schedule: Schedule, total_courses: int) -> bool:
        """
        Constraint 6: Course Assignment Completeness
        All courses must be scheduled without exception.
        """
        scheduled_course_ids = set()
        for scheduled_class in schedule.scheduled_classes:
            scheduled_course_ids.add(scheduled_class.course.course_id)
        
        return len(scheduled_course_ids) == total_courses and len(schedule.unscheduled_courses) == 0
    
    @staticmethod
    def validate_all_hard_constraints(schedule: Schedule, operating_hours: Dict[str, Tuple[datetime.time, datetime.time]], total_courses: int) -> Tuple[bool, List[str]]:
        """
        Validate all hard constraints and return (is_valid, list_of_violations)
        """
        violations = []
        
        if not HardConstraints.no_time_conflict(schedule):
            violations.append("Time conflict: Multiple courses scheduled in same lab at same time")
        
        if not HardConstraints.lecturer_availability(schedule):
            violations.append("Lecturer conflict: Lecturer teaching multiple courses at same time or unavailable")
        
        if not HardConstraints.operating_hours_constraint(schedule, operating_hours):
            violations.append("Operating hours: Classes scheduled outside laboratory operating hours")
        
        if not HardConstraints.course_duration_constraint(schedule):
            violations.append("Course duration: Courses not scheduled for required duration")
        
        if not HardConstraints.course_assignment_completeness(schedule, total_courses):
            violations.append("Course completeness: Not all courses are scheduled")
        
        return len(violations) == 0, violations
