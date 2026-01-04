from typing import List, Dict, Tuple
from models import Course, Laboratory, Lecturer, TimeSlot, ScheduledClass, Schedule, CourseType
import datetime

class SoftConstraints:
    """Evaluates soft constraints for schedule optimization"""
    
    @staticmethod
    def lecturer_time_preference_score(schedule: Schedule) -> float:
        """
        Soft Constraint 1: Lecturer Time Preference
        The schedule should consider preferred teaching times of lecturers.
        Returns: Score between 0-1 (higher is better)
        """
        total_classes = len(schedule.scheduled_classes)
        if total_classes == 0:
            return 1.0
        
        preferred_classes = 0
        
        for scheduled_class in schedule.scheduled_classes:
            lecturer = scheduled_class.course.assigned_lecturer
            time_slot = scheduled_class.time_slot
            
            # Check if this time slot is in lecturer's preferred times
            for preferred_time in lecturer.preferred_times:
                if (preferred_time.day == time_slot.day and
                    preferred_time.start_time <= time_slot.start_time and
                    preferred_time.end_time >= time_slot.end_time):
                    preferred_classes += 1
                    break
        
        return preferred_classes / total_classes
    
    @staticmethod
    def balanced_laboratory_usage_score(schedule: Schedule, laboratories: List[Laboratory]) -> float:
        """
        Soft Constraint 2: Balanced Laboratory Usage
        The system should distribute schedules evenly across available laboratories.
        Returns: Score between 0-1 (higher is better)
        """
        if not laboratories or len(schedule.scheduled_classes) == 0:
            return 1.0
        
        # Count usage per laboratory
        lab_usage = {}
        for lab in laboratories:
            lab_usage[lab.lab_id] = 0
        
        for scheduled_class in schedule.scheduled_classes:
            lab_usage[scheduled_class.laboratory.lab_id] += 1
        
        # Calculate standard deviation of usage
        usages = list(lab_usage.values())
        mean_usage = sum(usages) / len(usages)
        
        if mean_usage == 0:
            return 1.0
        
        variance = sum((usage - mean_usage) ** 2 for usage in usages) / len(usages)
        std_dev = variance ** 0.5
        
        # Lower standard deviation means more balanced usage
        # Convert to 0-1 scale where 1 is perfectly balanced
        max_possible_std = mean_usage  # Maximum possible standard deviation
        balance_score = max(0, 1 - (std_dev / max_possible_std))
        
        return balance_score
    
    @staticmethod
    def avoid_late_time_slots_score(schedule: Schedule) -> float:
        """
        Soft Constraint 3: Avoid Late Time Slots
        Courses should avoid late afternoon or evening sessions if possible.
        Returns: Score between 0-1 (higher is better)
        """
        total_classes = len(schedule.scheduled_classes)
        if total_classes == 0:
            return 1.0
        
        # Define "late" as after 4 PM (16:00)
        late_threshold = datetime.time(16, 0)
        early_classes = 0
        
        for scheduled_class in schedule.scheduled_classes:
            if scheduled_class.time_slot.start_time < late_threshold:
                early_classes += 1
        
        return early_classes / total_classes
    
    @staticmethod
    def practical_course_priority_score(schedule: Schedule) -> float:
        """
        Soft Constraint 4: Practical Course Priority
        Practical-based courses should be scheduled in appropriate time slots and laboratories.
        Returns: Score between 0-1 (higher is better)
        """
        practical_classes = []
        for scheduled_class in schedule.scheduled_classes:
            if scheduled_class.course.course_type == CourseType.PRACTICAL:
                practical_classes.append(scheduled_class)
        
        if not practical_classes:
            return 1.0  # No practical courses to evaluate
        
        well_scheduled_practicals = 0
        
        for scheduled_class in practical_classes:
            course = scheduled_class.course
            lab = scheduled_class.laboratory
            time_slot = scheduled_class.time_slot
            
            # Check if laboratory type is appropriate for practical course
            lab_appropriate = lab.lab_type in course.preferred_laboratory_types
            
            # Check if time slot is appropriate for practical work
            # Practical courses are better scheduled in longer, uninterrupted blocks
            # and during peak hours (e.g., 9 AM - 4 PM)
            time_appropriate = (
                time_slot.start_time >= datetime.time(9, 0) and
                time_slot.end_time <= datetime.time(16, 0) and
                (time_slot.end_time - time_slot.start_time) >= datetime.timedelta(hours=2)
            )
            
            if lab_appropriate and time_appropriate:
                well_scheduled_practicals += 1
        
        return well_scheduled_practicals / len(practical_classes)
    
    @staticmethod
    def schedule_compactness_score(schedule: Schedule) -> float:
        """
        Soft Constraint 5: Schedule Compactness
        Courses should be arranged to minimize idle time between sessions.
        Returns: Score between 0-1 (higher is better)
        """
        if len(schedule.scheduled_classes) < 2:
            return 1.0
        
        # Group classes by lecturer and day
        lecturer_day_classes = {}
        
        for scheduled_class in schedule.scheduled_classes:
            lecturer_id = scheduled_class.course.assigned_lecturer.lecturer_id
            day = scheduled_class.time_slot.day
            
            key = (lecturer_id, day)
            if key not in lecturer_day_classes:
                lecturer_day_classes[key] = []
            lecturer_day_classes[key].append(scheduled_class)
        
        # Calculate compactness for each lecturer-day combination
        total_gap_time = datetime.timedelta(0)
        total_class_time = datetime.timedelta(0)
        
        for (lecturer_id, day), classes in lecturer_day_classes.items():
            if len(classes) < 2:
                continue
            
            # Sort classes by start time
            classes.sort(key=lambda x: x.time_slot.start_time)
            
            for i in range(len(classes) - 1):
                current_class = classes[i]
                next_class = classes[i + 1]
                
                # Calculate gap between classes
                gap = next_class.time_slot.start_time - current_class.time_slot.end_time
                if gap > datetime.timedelta(0):
                    total_gap_time += gap
                
                # Add class duration
                class_duration = current_class.time_slot.end_time - current_class.time_slot.start_time
                total_class_time += class_duration
        
        # Calculate compactness score
        total_time = total_gap_time + total_class_time
        if total_time == datetime.timedelta(0):
            return 1.0
        
        compactness_ratio = total_class_time / total_time
        return compactness_ratio
    
    @staticmethod
    def calculate_overall_soft_constraint_score(schedule: Schedule, laboratories: List[Laboratory], weights: Optional[Dict[str, float]] = None) -> Tuple[float, Dict[str, float]]:
        """
        Calculate overall soft constraint score with optional weighting
        Returns: (overall_score, individual_scores)
        """
        if weights is None:
            weights = {
                'lecturer_preference': 0.25,
                'balanced_usage': 0.20,
                'avoid_late': 0.20,
                'practical_priority': 0.20,
                'compactness': 0.15
            }
        
        # Calculate individual scores
        scores = {
            'lecturer_preference': SoftConstraints.lecturer_time_preference_score(schedule),
            'balanced_usage': SoftConstraints.balanced_laboratory_usage_score(schedule, laboratories),
            'avoid_late': SoftConstraints.avoid_late_time_slots_score(schedule),
            'practical_priority': SoftConstraints.practical_course_priority_score(schedule),
            'compactness': SoftConstraints.schedule_compactness_score(schedule)
        }
        
        # Calculate weighted overall score
        overall_score = sum(scores[constraint] * weight for constraint, weight in weights.items())
        
        return overall_score, scores
