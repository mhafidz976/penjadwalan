from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from enum import Enum
import datetime

class CourseType(Enum):
    LECTURE = "lecture"
    PRACTICAL = "practical"
    SEMINAR = "seminar"

@dataclass
class TimeSlot:
    """Represents a time slot for scheduling"""
    day: str  # Monday, Tuesday, etc.
    start_time: datetime.time
    end_time: datetime.time
    slot_id: str
    
    def __str__(self):
        return f"{self.day} {self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')}"

@dataclass
class Laboratory:
    """Represents a laboratory room"""
    lab_id: str
    name: str
    capacity: int
    equipment: List[str]  # List of available equipment
    lab_type: str  # computer, physics, chemistry, etc.
    
    def __str__(self):
        return f"{self.name} ({self.lab_id}) - Capacity: {self.capacity}"

@dataclass
class Lecturer:
    """Represents a lecturer/instructor"""
    lecturer_id: str
    name: str
    department: str
    preferred_times: List[TimeSlot]  # Preferred teaching times
    unavailable_times: List[TimeSlot]  # Times when lecturer is not available
    max_courses_per_day: int = 4
    
    def is_available_at(self, time_slot: TimeSlot) -> bool:
        """Check if lecturer is available at given time slot"""
        for unavailable in self.unavailable_times:
            if (unavailable.day == time_slot.day and 
                unavailable.start_time <= time_slot.start_time and
                unavailable.end_time >= time_slot.end_time):
                return False
        return True

@dataclass
class Course:
    """Represents a course to be scheduled"""
    course_id: str
    name: str
    course_type: CourseType
    credit_hours: int
    duration_weeks: int
    required_equipment: List[str]
    preferred_laboratory_types: List[str]
    assigned_lecturer: Lecturer
    max_students: int
    
    def get_required_duration_hours(self) -> int:
        """Calculate total required hours based on credit hours"""
        # Typically 1 credit = 1 hour per week
        return self.credit_hours
    
    def __str__(self):
        return f"{self.name} ({self.course_id}) - {self.credit_hours} credits - {self.course_type.value}"

@dataclass
class ScheduledClass:
    """Represents a scheduled class instance"""
    course: Course
    laboratory: Laboratory
    time_slot: TimeSlot
    session_number: int  # For multi-session courses
    
    def __str__(self):
        return f"{self.course.name} - {self.time_slot} - {self.laboratory.name}"

@dataclass
class Schedule:
    """Represents a complete schedule"""
    scheduled_classes: List[ScheduledClass]
    unscheduled_courses: List[Course]
    
    def get_classes_by_day(self, day: str) -> List[ScheduledClass]:
        """Get all classes scheduled for a specific day"""
        return [cls for cls in self.scheduled_classes if cls.time_slot.day == day]
    
    def get_classes_by_laboratory(self, lab_id: str) -> List[ScheduledClass]:
        """Get all classes scheduled in a specific laboratory"""
        return [cls for cls in self.scheduled_classes if cls.laboratory.lab_id == lab_id]
    
    def get_classes_by_lecturer(self, lecturer_id: str) -> List[ScheduledClass]:
        """Get all classes taught by a specific lecturer"""
        return [cls for cls in self.scheduled_classes if cls.course.assigned_lecturer.lecturer_id == lecturer_id]
