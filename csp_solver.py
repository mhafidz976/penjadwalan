from typing import List, Dict, Tuple, Optional, Set
import random
import itertools
from models import Course, Laboratory, Lecturer, TimeSlot, ScheduledClass, Schedule
from constraints import HardConstraints
from soft_constraints import SoftConstraints
import datetime

class CSPSolver:
    """Constraint Satisfaction Problem Solver for course scheduling"""
    
    def __init__(self, courses: List[Course], laboratories: List[Laboratory], 
                 time_slots: List[TimeSlot], operating_hours: Dict[str, Tuple[datetime.time, datetime.time]]):
        self.courses = courses
        self.laboratories = laboratories
        self.time_slots = time_slots
        self.operating_hours = operating_hours
        self.domains = self._initialize_domains()
        self.assignments = {}
        
    def _initialize_domains(self) -> Dict[str, List[Tuple[str, str]]]:
        """
        Initialize domains for each course.
        Domain is a list of (lab_id, time_slot_id) tuples that are valid for the course.
        """
        domains = {}
        
        for course in self.courses:
            valid_assignments = []
            
            for lab in self.laboratories:
                # Check if laboratory is appropriate for this course
                if lab.lab_type not in course.preferred_laboratory_types:
                    continue
                
                # Check if laboratory has sufficient capacity
                if lab.capacity < course.max_students:
                    continue
                
                # Check if laboratory has required equipment
                if not all(eq in lab.equipment for eq in course.required_equipment):
                    continue
                
                for time_slot in self.time_slots:
                    # Check if lecturer is available at this time
                    if not course.assigned_lecturer.is_available_at(time_slot):
                        continue
                    
                    # Check if time slot is within operating hours
                    if time_slot.day in self.operating_hours:
                        open_time, close_time = self.operating_hours[time_slot.day]
                        if (time_slot.start_time < open_time or 
                            time_slot.end_time > close_time):
                            continue
                    
                    valid_assignments.append((lab.lab_id, time_slot.slot_id))
            
            domains[course.course_id] = valid_assignments
        
        return domains
    
    def _is_assignment_valid(self, course_id: str, lab_id: str, time_slot_id: str) -> bool:
        """Check if assigning a course to a lab and time slot violates any hard constraints"""
        # Create a temporary schedule with this assignment
        temp_scheduled_classes = []
        
        # Add existing assignments
        for assigned_course_id, (assigned_lab_id, assigned_time_slot_id) in self.assignments.items():
            course = next(c for c in self.courses if c.course_id == assigned_course_id)
            lab = next(l for l in self.laboratories if l.lab_id == assigned_lab_id)
            time_slot = next(t for t in self.time_slots if t.slot_id == assigned_time_slot_id)
            
            temp_scheduled_classes.append(ScheduledClass(
                course=course,
                laboratory=lab,
                time_slot=time_slot,
                session_number=1
            ))
        
        # Add the new assignment
        course = next(c for c in self.courses if c.course_id == course_id)
        lab = next(l for l in self.laboratories if l.lab_id == lab_id)
        time_slot = next(t for t in self.time_slots if t.slot_id == time_slot_id)
        
        temp_scheduled_classes.append(ScheduledClass(
            course=course,
            laboratory=lab,
            time_slot=time_slot,
            session_number=1
        ))
        
        temp_schedule = Schedule(
            scheduled_classes=temp_scheduled_classes,
            unscheduled_courses=[]
        )
        
        # Check hard constraints
        is_valid, violations = HardConstraints.validate_all_hard_constraints(
            temp_schedule, self.operating_hours, len(self.courses)
        )
        
        return is_valid
    
    def _select_unassigned_variable(self, unassigned_courses: List[str]) -> str:
        """Select the course with the fewest remaining values (MRV heuristic)"""
        min_domain_size = float('inf')
        selected_course = None
        
        for course_id in unassigned_courses:
            domain_size = len(self.domains[course_id])
            if domain_size < min_domain_size:
                min_domain_size = domain_size
                selected_course = course_id
        
        return selected_course
    
    def _order_domain_values(self, course_id: str) -> List[Tuple[str, str]]:
        """Order domain values using least-constraining-value heuristic"""
        domain_values = self.domains[course_id]
        
        # Count constraints for each value
        value_constraints = {}
        for lab_id, time_slot_id in domain_values:
            constraint_count = 0
            
            # Check how many other courses this assignment would constrain
            for other_course_id, other_domain in self.domains.items():
                if other_course_id == course_id:
                    continue
                
                for other_lab_id, other_time_slot_id in other_domain:
                    # If same lab or same time, it constrains the other course
                    if lab_id == other_lab_id or time_slot_id == other_time_slot_id:
                        constraint_count += 1
            
            value_constraints[(lab_id, time_slot_id)] = constraint_count
        
        # Sort by least constraining first
        sorted_values = sorted(domain_values, key=lambda x: value_constraints[x])
        return sorted_values
    
    def _forward_checking(self, course_id: str, lab_id: str, time_slot_id: str) -> bool:
        """Perform forward checking to detect early failures"""
        # Create a copy of domains to modify
        temp_domains = {k: v[:] for k, v in self.domains.items()}
        
        # Remove conflicting values from other courses' domains
        for other_course_id in self.domains:
            if other_course_id == course_id:
                continue
            
            # Remove values that conflict with the current assignment
            new_domain = []
            for other_lab_id, other_time_slot_id in temp_domains[other_course_id]:
                # Check for conflicts
                if (lab_id == other_lab_id or time_slot_id == other_time_slot_id):
                    # This would conflict, so remove it
                    continue
                new_domain.append((other_lab_id, other_time_slot_id))
            
            temp_domains[other_course_id] = new_domain
            
            # If any domain becomes empty, this assignment leads to failure
            if len(temp_domains[other_course_id]) == 0:
                return False
        
        return True
    
    def backtrack(self) -> Optional[Dict[str, Tuple[str, str]]]:
        """Main backtracking algorithm with forward checking and heuristics"""
        unassigned_courses = [course_id for course_id in self.courses if course_id not in self.assignments]
        
        # If all courses are assigned, we found a solution
        if not unassigned_courses:
            return self.assignments
        
        # Select course using MRV heuristic
        course_id = self._select_unassigned_variable(unassigned_courses)
        
        # Try values in order of least constraining
        for lab_id, time_slot_id in self._order_domain_values(course_id):
            if self._is_assignment_valid(course_id, lab_id, time_slot_id):
                # Make assignment
                self.assignments[course_id] = (lab_id, time_slot_id)
                
                # Forward checking
                if self._forward_checking(course_id, lab_id, time_slot_id):
                    # Recursively continue
                    result = self.backtrack()
                    if result is not None:
                        return result
                
                # Backtrack
                del self.assignments[course_id]
        
        return None
    
    def solve(self, max_attempts: int = 100) -> Optional[Schedule]:
        """
        Solve the CSP problem using backtracking with heuristics
        Returns a valid schedule if found, None otherwise
        """
        for attempt in range(max_attempts):
            # Reset assignments
            self.assignments = {}
            
            # Shuffle domains to add randomness for different attempts
            for course_id in self.domains:
                random.shuffle(self.domains[course_id])
            
            # Try to find a solution
            solution = self.backtrack()
            
            if solution is not None:
                # Convert solution to Schedule object
                scheduled_classes = []
                
                for course_id, (lab_id, time_slot_id) in solution.items():
                    course = next(c for c in self.courses if c.course_id == course_id)
                    lab = next(l for l in self.laboratories if l.lab_id == lab_id)
                    time_slot = next(t for t in self.time_slots if t.slot_id == time_slot_id)
                    
                    scheduled_classes.append(ScheduledClass(
                        course=course,
                        laboratory=lab,
                        time_slot=time_slot,
                        session_number=1
                    ))
                
                return Schedule(
                    scheduled_classes=scheduled_classes,
                    unscheduled_courses=[]
                )
        
        return None
    
    def get_solution_quality(self, schedule: Schedule) -> Tuple[float, Dict[str, float]]:
        """Evaluate the quality of a solution based on soft constraints"""
        overall_score, individual_scores = SoftConstraints.calculate_overall_soft_constraint_score(
            schedule, self.laboratories
        )
        return overall_score, individual_scores
