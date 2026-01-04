from typing import List, Dict, Optional, Tuple
import json
import datetime
from models import Course, Laboratory, Lecturer, TimeSlot, ScheduledClass, Schedule, CourseType
from csp_solver import CSPSolver
from constraints import HardConstraints
from soft_constraints import SoftConstraints

class ScheduleGenerator:
    """Main schedule generator and optimizer"""
    
    def __init__(self):
        self.courses = []
        self.laboratories = []
        self.lecturers = []
        self.time_slots = []
        self.operating_hours = {}
        
    def setup_default_data(self):
        """Setup default sample data for testing"""
        # Create time slots (Monday-Friday, 8 AM - 6 PM, 2-hour slots)
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        time_ranges = [
            (datetime.time(8, 0), datetime.time(10, 0)),
            (datetime.time(10, 0), datetime.time(12, 0)),
            (datetime.time(13, 0), datetime.time(15, 0)),
            (datetime.time(15, 0), datetime.time(17, 0)),
            (datetime.time(17, 0), datetime.time(19, 0))
        ]
        
        slot_id = 1
        for day in days:
            for start_time, end_time in time_ranges:
                self.time_slots.append(TimeSlot(
                    day=day,
                    start_time=start_time,
                    end_time=end_time,
                    slot_id=f"slot_{slot_id}"
                ))
                slot_id += 1
        
        # Set operating hours (8 AM - 7 PM)
        for day in days:
            self.operating_hours[day] = (datetime.time(8, 0), datetime.time(19, 0))
        
        # Create laboratories
        self.laboratories = [
            Laboratory("lab_001", "Computer Lab 1", 30, ["Computers", "Projector", "Internet"], "computer"),
            Laboratory("lab_002", "Computer Lab 2", 25, ["Computers", "Projector", "Internet"], "computer"),
            Laboratory("lab_003", "Physics Lab", 20, ["Microscope", "Projector", "Experimental Equipment"], "physics"),
            Laboratory("lab_004", "Chemistry Lab", 15, ["Bunsen Burner", "Safety Equipment", "Projector"], "chemistry"),
            Laboratory("lab_005", "General Lab", 35, ["Projector", "Whiteboard", "Internet"], "general")
        ]
        
        # Create lecturers
        self.lecturers = [
            Lecturer("lec_001", "Dr. Smith", "Computer Science", 
                    [self.time_slots[i] for i in [0, 1, 5, 6, 10, 11]],  # Preferred times
                    [self.time_slots[i] for i in [4, 9, 14, 19, 20, 21, 22, 23, 24]],  # Unavailable times
                    4),
            Lecturer("lec_002", "Prof. Johnson", "Computer Science",
                    [self.time_slots[i] for i in [2, 3, 7, 8, 12, 13]],
                    [self.time_slots[i] for i in [0, 5, 10, 15, 20, 21, 22, 23, 24]],
                    3),
            Lecturer("lec_003", "Dr. Brown", "Physics",
                    [self.time_slots[i] for i in [0, 2, 5, 7, 10, 12]],
                    [self.time_slots[i] for i in [4, 9, 14, 19, 20, 21, 22, 23, 24]],
                    4),
            Lecturer("lec_004", "Prof. Davis", "Chemistry",
                    [self.time_slots[i] for i in [1, 3, 6, 8, 11, 13]],
                    [self.time_slots[i] for i in [0, 5, 10, 15, 20, 21, 22, 23, 24]],
                    3),
            Lecturer("lec_005", "Dr. Wilson", "Mathematics",
                    [self.time_slots[i] for i in [0, 1, 2, 3, 5, 6, 7, 8]],
                    [self.time_slots[i] for i in [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]],
                    5)
        ]
        
        # Create 10 courses as specified
        self.courses = [
            Course("cs_101", "Introduction to Programming", CourseType.PRACTICAL, 3, 16,
                  ["Computers", "Projector"], ["computer"], self.lecturers[0], 25),
            Course("cs_102", "Data Structures", CourseType.PRACTICAL, 3, 16,
                  ["Computers", "Projector"], ["computer"], self.lecturers[0], 25),
            Course("cs_201", "Algorithms", CourseType.LECTURE, 2, 16,
                  ["Projector"], ["general", "computer"], self.lecturers[1], 30),
            Course("cs_202", "Database Systems", CourseType.PRACTICAL, 3, 16,
                  ["Computers", "Projector", "Internet"], ["computer"], self.lecturers[1], 25),
            Course("phy_101", "General Physics", CourseType.PRACTICAL, 3, 16,
                  ["Microscope", "Projector"], ["physics"], self.lecturers[2], 20),
            Course("phy_201", "Quantum Physics", CourseType.LECTURE, 2, 16,
                  ["Projector"], ["general"], self.lecturers[2], 25),
            Course("chem_101", "General Chemistry", CourseType.PRACTICAL, 3, 16,
                  ["Bunsen Burner", "Safety Equipment"], ["chemistry"], self.lecturers[3], 15),
            Course("chem_201", "Organic Chemistry", CourseType.PRACTICAL, 3, 16,
                  ["Bunsen Burner", "Safety Equipment"], ["chemistry"], self.lecturers[3], 15),
            Course("math_101", "Calculus I", CourseType.LECTURE, 2, 16,
                  ["Projector", "Whiteboard"], ["general"], self.lecturers[4], 35),
            Course("math_201", "Linear Algebra", CourseType.LECTURE, 2, 16,
                  ["Projector", "Whiteboard"], ["general"], self.lecturers[4], 30)
        ]
    
    def generate_schedule(self, max_solutions: int = 10) -> Tuple[Optional[Schedule], List[Schedule]]:
        """
        Generate optimal schedule using CSP solver
        Returns: (best_schedule, all_valid_schedules)
        """
        # Create CSP solver
        solver = CSPSolver(self.courses, self.laboratories, self.time_slots, self.operating_hours)
        
        # Generate multiple valid schedules
        valid_schedules = []
        
        for i in range(max_solutions):
            schedule = solver.solve(max_attempts=50)
            if schedule is not None:
                # Calculate quality score
                quality_score, individual_scores = solver.get_solution_quality(schedule)
                schedule.quality_score = quality_score
                schedule.individual_scores = individual_scores
                valid_schedules.append(schedule)
        
        if not valid_schedules:
            return None, []
        
        # Sort by quality score (highest first)
        valid_schedules.sort(key=lambda s: s.quality_score, reverse=True)
        
        return valid_schedules[0], valid_schedules
    
    def validate_schedule(self, schedule: Schedule) -> Tuple[bool, List[str]]:
        """Validate a schedule against all hard constraints"""
        return HardConstraints.validate_all_hard_constraints(
            schedule, self.operating_hours, len(self.courses)
        )
    
    def analyze_schedule_quality(self, schedule: Schedule) -> Dict[str, float]:
        """Analyze schedule quality based on soft constraints"""
        overall_score, individual_scores = SoftConstraints.calculate_overall_soft_constraint_score(
            schedule, self.laboratories
        )
        
        return {
            'overall_score': overall_score,
            'individual_scores': individual_scores
        }
    
    def export_schedule_to_json(self, schedule: Schedule, filename: str = "schedule.json"):
        """Export schedule to JSON file"""
        schedule_data = {
            'scheduled_classes': [
                {
                    'course_id': cls.course.course_id,
                    'course_name': cls.course.name,
                    'lecturer': cls.course.assigned_lecturer.name,
                    'laboratory': cls.laboratory.name,
                    'day': cls.time_slot.day,
                    'start_time': cls.time_slot.start_time.strftime('%H:%M'),
                    'end_time': cls.time_slot.end_time.strftime('%H:%M'),
                    'course_type': cls.course.course_type.value
                }
                for cls in schedule.scheduled_classes
            ],
            'quality_score': getattr(schedule, 'quality_score', 0),
            'individual_scores': getattr(schedule, 'individual_scores', {})
        }
        
        with open(filename, 'w') as f:
            json.dump(schedule_data, f, indent=2)
    
    def import_schedule_from_json(self, filename: str = "schedule.json") -> Optional[Schedule]:
        """Import schedule from JSON file"""
        try:
            with open(filename, 'r') as f:
                schedule_data = json.load(f)
            
            scheduled_classes = []
            
            for cls_data in schedule_data['scheduled_classes']:
                # Find corresponding objects
                course = next((c for c in self.courses if c.course_id == cls_data['course_id']), None)
                lab = next((l for l in self.laboratories if l.name == cls_data['laboratory']), None)
                time_slot = next((t for t in self.time_slots 
                                 if t.day == cls_data['day'] and 
                                 t.start_time.strftime('%H:%M') == cls_data['start_time']), None)
                
                if course and lab and time_slot:
                    scheduled_classes.append(ScheduledClass(
                        course=course,
                        laboratory=lab,
                        time_slot=time_slot,
                        session_number=1
                    ))
            
            schedule = Schedule(
                scheduled_classes=scheduled_classes,
                unscheduled_courses=[]
            )
            
            if 'quality_score' in schedule_data:
                schedule.quality_score = schedule_data['quality_score']
            if 'individual_scores' in schedule_data:
                schedule.individual_scores = schedule_data['individual_scores']
            
            return schedule
            
        except FileNotFoundError:
            return None
    
    def print_schedule_summary(self, schedule: Schedule):
        """Print a formatted summary of the schedule"""
        print("\n" + "="*80)
        print("SCHEDULE SUMMARY")
        print("="*80)
        
        # Group by day
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        
        for day in days:
            day_classes = schedule.get_classes_by_day(day)
            if day_classes:
                print(f"\n{day.upper()}")
                print("-" * 40)
                
                # Sort by start time
                day_classes.sort(key=lambda x: x.time_slot.start_time)
                
                for cls in day_classes:
                    print(f"{cls.time_slot.start_time.strftime('%H:%M')}-{cls.time_slot.end_time.strftime('%H:%M')} | "
                          f"{cls.course.name} | {cls.laboratory.name} | {cls.course.assigned_lecturer.name}")
        
        # Print quality metrics
        if hasattr(schedule, 'quality_score'):
            print(f"\nQUALITY SCORE: {schedule.quality_score:.3f}")
            if hasattr(schedule, 'individual_scores'):
                print("Individual Scores:")
                for metric, score in schedule.individual_scores.items():
                    print(f"  {metric}: {score:.3f}")
        
        print("="*80)
