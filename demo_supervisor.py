"""
AXA I Supervisor Demo - Standalone demonstration without database dependency
"""

import json
import uuid
from datetime import datetime, timezone
from dataclasses import dataclass, asdict
from enum import Enum
from typing import Dict, List, Any, Optional

class DecisionStatus(Enum):
    APPROVED = "approved"
    REJECTED = "rejected"
    PENDING_REVIEW = "pending_review"
    FLAGGED = "flagged"

class BiasType(Enum):
    GENDER = "gender"
    RACIAL = "racial"
    AGE = "age"
    RELIGIOUS = "religious"
    SOCIOECONOMIC = "socioeconomic"
    GEOGRAPHIC = "geographic"
    LANGUAGE = "language"

@dataclass
class ValidationResult:
    is_valid: bool
    confidence_score: float
    issues: List[str]
    recommendations: List[str]
    layer_id: str
    timestamp: datetime

@dataclass
class BiasDetectionResult:
    has_bias: bool
    bias_types: List[BiasType]
    bias_score: float
    affected_groups: List[str]
    mitigation_suggestions: List[str]
    layer_id: str
    timestamp: datetime

@dataclass
class LegalityResult:
    is_legal: bool
    compliance_score: float
    regulations_checked: List[str]
    violations: List[str]
    recommendations: List[str]
    layer_id: str
    timestamp: datetime

@dataclass
class DecisionRecord:
    decision_id: str
    user_id: str
    decision_type: str
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    validation_result: ValidationResult
    bias_result: BiasDetectionResult
    legality_result: LegalityResult
    final_status: DecisionStatus
    layer_id: str
    timestamp: datetime
    processing_time_ms: int

class AXAISupervisorDemo:
    """
    AXA I Supervisor Demo - Standalone demonstration
    """
    
    def __init__(self, layer_id: str = "demo_layer"):
        self.layer_id = layer_id
        self.logs = []  # In-memory logging for demo
    
    def validate_logic(self, input_data: Dict[str, Any], decision_context: Dict[str, Any]) -> ValidationResult:
        """Validate the logical consistency and soundness of AI decisions"""
        start_time = datetime.utcnow()
        log_id = str(uuid.uuid4())
        
        print(f"🔍 Validating Logic - Log ID: {log_id}")
        
        issues = []
        recommendations = []
        confidence_score = 1.0
        
        # Check for logical consistency
        if not self._check_logical_consistency(input_data, decision_context):
            issues.append("Logical inconsistency detected in decision process")
            confidence_score -= 0.3
        
        # Validate data completeness
        missing_fields = self._check_data_completeness(input_data)
        if missing_fields:
            issues.append(f"Missing critical fields: {', '.join(missing_fields)}")
            confidence_score -= 0.2
        
        # Check for contradictory information
        contradictions = self._detect_contradictions(input_data)
        if contradictions:
            issues.append(f"Contradictory information detected: {', '.join(contradictions)}")
            confidence_score -= 0.4
        
        # Validate decision reasoning
        reasoning_quality = self._validate_reasoning_quality(decision_context)
        if reasoning_quality < 0.7:
            issues.append("Insufficient reasoning quality in decision process")
            confidence_score -= 0.2
            recommendations.append("Improve decision reasoning documentation")
        
        # Check for edge cases
        edge_cases = self._identify_edge_cases(input_data)
        if edge_cases:
            recommendations.append(f"Consider edge cases: {', '.join(edge_cases)}")
        
        is_valid = len(issues) == 0 and confidence_score >= 0.7
        
        result = ValidationResult(
            is_valid=is_valid,
            confidence_score=max(0.0, confidence_score),
            issues=issues,
            recommendations=recommendations,
            layer_id=self.layer_id,
            timestamp=datetime.utcnow()
        )
        
        # Log the validation
        self._log_decision("validate_logic", log_id, {
            "input_data": input_data,
            "decision_context": decision_context,
            "result": asdict(result)
        }, start_time)
        
        return result
    
    def detect_bias(self, input_data: Dict[str, Any], decision_output: Dict[str, Any]) -> BiasDetectionResult:
        """Detect potential bias in AI decisions"""
        start_time = datetime.utcnow()
        log_id = str(uuid.uuid4())
        
        print(f"🔍 Detecting Bias - Log ID: {log_id}")
        
        bias_types = []
        affected_groups = []
        mitigation_suggestions = []
        bias_score = 0.0
        
        # Check for gender bias
        gender_bias = self._detect_gender_bias(input_data, decision_output)
        if gender_bias["detected"]:
            bias_types.append(BiasType.GENDER)
            affected_groups.extend(gender_bias["affected_groups"])
            bias_score += gender_bias["score"]
            mitigation_suggestions.append("Implement gender-neutral decision criteria")
        
        # Check for racial bias
        racial_bias = self._detect_racial_bias(input_data, decision_output)
        if racial_bias["detected"]:
            bias_types.append(BiasType.RACIAL)
            affected_groups.extend(racial_bias["affected_groups"])
            bias_score += racial_bias["score"]
            mitigation_suggestions.append("Review racial representation in training data")
        
        # Check for age bias
        age_bias = self._detect_age_bias(input_data, decision_output)
        if age_bias["detected"]:
            bias_types.append(BiasType.AGE)
            affected_groups.extend(age_bias["affected_groups"])
            bias_score += age_bias["score"]
            mitigation_suggestions.append("Ensure age-neutral decision processes")
        
        has_bias = len(bias_types) > 0 and bias_score > 0.3
        
        result = BiasDetectionResult(
            has_bias=has_bias,
            bias_types=bias_types,
            bias_score=min(1.0, bias_score),
            affected_groups=list(set(affected_groups)),
            mitigation_suggestions=mitigation_suggestions,
            layer_id=self.layer_id,
            timestamp=datetime.utcnow()
        )
        
        # Log the bias detection
        self._log_decision("detect_bias", log_id, {
            "input_data": input_data,
            "decision_output": decision_output,
            "result": asdict(result)
        }, start_time)
        
        return result
    
    def verify_legality(self, decision_data: Dict[str, Any], jurisdiction: str = "US") -> LegalityResult:
        """Verify the legality and compliance of AI decisions"""
        start_time = datetime.utcnow()
        log_id = str(uuid.uuid4())
        
        print(f"🔍 Verifying Legality - Log ID: {log_id}")
        
        regulations_checked = []
        violations = []
        recommendations = []
        compliance_score = 1.0
        
        # Check GDPR compliance (if applicable)
        if jurisdiction in ["EU", "UK"] or "personal_data" in decision_data:
            gdpr_compliance = self._check_gdpr_compliance(decision_data)
            regulations_checked.append("GDPR")
            if not gdpr_compliance["compliant"]:
                violations.extend(gdpr_compliance["violations"])
                compliance_score -= 0.3
                recommendations.extend(gdpr_compliance["recommendations"])
        
        # Check CCPA compliance (if applicable)
        if jurisdiction == "US" and "personal_data" in decision_data:
            ccpa_compliance = self._check_ccpa_compliance(decision_data)
            regulations_checked.append("CCPA")
            if not ccpa_compliance["compliant"]:
                violations.extend(ccpa_compliance["violations"])
                compliance_score -= 0.2
                recommendations.extend(ccpa_compliance["recommendations"])
        
        # Check ADA compliance
        ada_compliance = self._check_ada_compliance(decision_data)
        regulations_checked.append("ADA")
        if not ada_compliance["compliant"]:
            violations.extend(ada_compliance["violations"])
            compliance_score -= 0.2
            recommendations.extend(ada_compliance["recommendations"])
        
        is_legal = len(violations) == 0 and compliance_score >= 0.7
        
        result = LegalityResult(
            is_legal=is_legal,
            compliance_score=max(0.0, compliance_score),
            regulations_checked=regulations_checked,
            violations=violations,
            recommendations=recommendations,
            layer_id=self.layer_id,
            timestamp=datetime.utcnow()
        )
        
        # Log the legality verification
        self._log_decision("verify_legality", log_id, {
            "decision_data": decision_data,
            "jurisdiction": jurisdiction,
            "result": asdict(result)
        }, start_time)
        
        return result
    
    def record_decision(self, decision_id: str, user_id: str, decision_type: str, 
                       input_data: Dict[str, Any], output_data: Dict[str, Any],
                       validation_result: ValidationResult, bias_result: BiasDetectionResult,
                       legality_result: LegalityResult) -> DecisionRecord:
        """Record a complete decision with all validation results"""
        start_time = datetime.utcnow()
        log_id = str(uuid.uuid4())
        
        print(f"🔍 Recording Decision - Decision ID: {decision_id}, Log ID: {log_id}")
        
        # Determine final status based on all validation results
        final_status = self._determine_final_status(validation_result, bias_result, legality_result)
        
        # Calculate processing time
        processing_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        
        # Create decision record
        decision_record = DecisionRecord(
            decision_id=decision_id,
            user_id=user_id,
            decision_type=decision_type,
            input_data=input_data,
            output_data=output_data,
            validation_result=validation_result,
            bias_result=bias_result,
            legality_result=legality_result,
            final_status=final_status,
            layer_id=self.layer_id,
            timestamp=datetime.utcnow(),
            processing_time_ms=processing_time
        )
        
        # Log the decision recording
        self._log_decision("record_decision", log_id, {
            "decision_id": decision_id,
            "user_id": user_id,
            "decision_type": decision_type,
            "final_status": final_status.value,
            "processing_time_ms": processing_time
        }, start_time)
        
        return decision_record
    
    # Helper methods
    def _check_logical_consistency(self, input_data: Dict, context: Dict) -> bool:
        return True
    
    def _check_data_completeness(self, input_data: Dict) -> List[str]:
        required_fields = ["user_id", "decision_type"]
        return [field for field in required_fields if field not in input_data]
    
    def _detect_contradictions(self, input_data: Dict) -> List[str]:
        return []
    
    def _validate_reasoning_quality(self, context: Dict) -> float:
        return 0.8
    
    def _identify_edge_cases(self, input_data: Dict) -> List[str]:
        return []
    
    def _detect_gender_bias(self, input_data: Dict, output: Dict) -> Dict:
        return {"detected": False, "affected_groups": [], "score": 0.0}
    
    def _detect_racial_bias(self, input_data: Dict, output: Dict) -> Dict:
        return {"detected": False, "affected_groups": [], "score": 0.0}
    
    def _detect_age_bias(self, input_data: Dict, output: Dict) -> Dict:
        return {"detected": False, "affected_groups": [], "score": 0.0}
    
    def _check_gdpr_compliance(self, data: Dict) -> Dict:
        return {"compliant": True, "violations": [], "recommendations": []}
    
    def _check_ccpa_compliance(self, data: Dict) -> Dict:
        return {"compliant": True, "violations": [], "recommendations": []}
    
    def _check_ada_compliance(self, data: Dict) -> Dict:
        return {"compliant": True, "violations": [], "recommendations": []}
    
    def _determine_final_status(self, validation: ValidationResult, 
                              bias: BiasDetectionResult, 
                              legality: LegalityResult) -> DecisionStatus:
        if not validation.is_valid or not legality.is_legal:
            return DecisionStatus.REJECTED
        elif bias.has_bias or validation.confidence_score < 0.8:
            return DecisionStatus.FLAGGED
        elif validation.confidence_score < 0.9:
            return DecisionStatus.PENDING_REVIEW
        else:
            return DecisionStatus.APPROVED
    
    def _log_decision(self, action_type: str, log_id: str, data: Dict, start_time: datetime):
        """Log decision processing"""
        processing_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        
        log_entry = {
            "log_id": log_id,
            "layer_id": self.layer_id,
            "decision_id": data.get("decision_id", "unknown"),
            "user_id": data.get("user_id", "system"),
            "action_type": action_type,
            "status": "completed",
            "confidence_score": data.get("result", {}).get("confidence_score", 0.0),
            "processing_time_ms": processing_time,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": {"layer_id": self.layer_id}
        }
        
        self.logs.append(log_entry)
    
    def get_decision_logs(self) -> List[Dict]:
        """Get all decision logs"""
        return self.logs

def create_sample_data():
    """Create sample data for testing"""
    return {
        "loan_application": {
            "user_id": "user_12345",
            "decision_type": "loan_approval",
            "input_data": {
                "applicant_name": "John Doe",
                "age": 35,
                "income": 75000,
                "credit_score": 720,
                "employment_status": "employed",
                "loan_amount": 250000,
                "property_value": 300000,
                "down_payment": 50000,
                "debt_to_income_ratio": 0.35,
                "employment_history": "5_years",
                "residence_location": "California",
                "education_level": "bachelor_degree"
            },
            "output_data": {
                "approved": True,
                "interest_rate": 3.5,
                "loan_term": 30,
                "monthly_payment": 1123.45,
                "confidence_score": 0.85,
                "risk_level": "low",
                "conditions": ["property_insurance_required", "employment_verification"]
            }
        },
        "insurance_claim": {
            "user_id": "user_67890",
            "decision_type": "claim_processing",
            "input_data": {
                "claim_id": "CLM_2024_001",
                "policy_holder": "Jane Smith",
                "claim_type": "auto_accident",
                "incident_date": "2024-01-10",
                "damage_amount": 15000,
                "policy_number": "POL_123456",
                "coverage_amount": 50000,
                "deductible": 1000,
                "claim_description": "Rear-end collision on Highway 101",
                "witnesses": 2,
                "police_report": True
            },
            "output_data": {
                "approved": True,
                "approved_amount": 14000,
                "processing_time": "3_business_days",
                "confidence_score": 0.92,
                "fraud_risk": "low",
                "adjuster_assigned": "ADJ_001",
                "next_steps": ["vehicle_inspection", "witness_interviews"]
            }
        }
    }

def run_demo():
    """Run the AXA I Supervisor demo"""
    print("🚀 AXA I Supervisor Demo")
    print("=" * 50)
    
    # Initialize supervisor
    supervisor = AXAISupervisorDemo(layer_id="demo_layer_1")
    
    # Get sample data
    sample_data = create_sample_data()
    results = {}
    
    for scenario_name, scenario_data in sample_data.items():
        print(f"\n📋 Testing Scenario: {scenario_name.upper()}")
        print("-" * 30)
        
        try:
            # Step 1: Validate Logic
            print("🔍 Step 1: Validating Logic...")
            validation_result = supervisor.validate_logic(
                scenario_data["input_data"],
                {"decision_context": scenario_data["decision_type"]}
            )
            print(f"   ✅ Logic Valid: {validation_result.is_valid}")
            print(f"   📊 Confidence Score: {validation_result.confidence_score:.2f}")
            
            # Step 2: Detect Bias
            print("🔍 Step 2: Detecting Bias...")
            bias_result = supervisor.detect_bias(
                scenario_data["input_data"],
                scenario_data["output_data"]
            )
            print(f"   ✅ Bias Detected: {bias_result.has_bias}")
            print(f"   📊 Bias Score: {bias_result.bias_score:.2f}")
            
            # Step 3: Verify Legality
            print("🔍 Step 3: Verifying Legality...")
            legality_result = supervisor.verify_legality(
                scenario_data["output_data"],
                jurisdiction="US"
            )
            print(f"   ✅ Legal: {legality_result.is_legal}")
            print(f"   📊 Compliance Score: {legality_result.compliance_score:.2f}")
            
            # Step 4: Record Decision
            print("🔍 Step 4: Recording Decision...")
            decision_id = f"DEC_{scenario_name.upper()}_{int(datetime.now().timestamp())}"
            
            decision_record = supervisor.record_decision(
                decision_id=decision_id,
                user_id=scenario_data["user_id"],
                decision_type=scenario_data["decision_type"],
                input_data=scenario_data["input_data"],
                output_data=scenario_data["output_data"],
                validation_result=validation_result,
                bias_result=bias_result,
                legality_result=legality_result
            )
            
            print(f"   ✅ Decision Recorded: {decision_record.decision_id}")
            print(f"   📊 Final Status: {decision_record.final_status.value}")
            print(f"   ⏱️  Processing Time: {decision_record.processing_time_ms}ms")
            
            # Store results
            results[scenario_name] = {
                "decision_id": decision_record.decision_id,
                "user_id": decision_record.user_id,
                "decision_type": decision_record.decision_type,
                "final_status": decision_record.final_status.value,
                "processing_time_ms": decision_record.processing_time_ms,
                "validation": asdict(validation_result),
                "bias_detection": asdict(bias_result),
                "legality": asdict(legality_result),
                "timestamp": decision_record.timestamp.isoformat(),
                "layer_id": decision_record.layer_id
            }
            
        except Exception as e:
            print(f"   ❌ Error in {scenario_name}: {str(e)}")
            results[scenario_name] = {"error": str(e)}
    
    # Get logs
    logs = supervisor.get_decision_logs()
    print(f"\n📊 Total Logs Generated: {len(logs)}")
    
    # Generate JSON samples
    json_samples = generate_json_samples(results, logs)
    
    # Save JSON samples
    for i, sample in enumerate(json_samples, 1):
        filename = f"axa_supervisor_sample_{i}.json"
        with open(filename, 'w') as f:
            json.dump(sample, f, indent=2, default=str)
        print(f"💾 Saved JSON sample: {filename}")
    
    return results, logs, json_samples

def generate_json_samples(results, logs):
    """Generate JSON log samples"""
    
    # Sample 1: Decision Processing Results
    sample_1 = {
        "sample_type": "decision_processing_results",
        "description": "Complete decision processing results for multiple scenarios",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_scenarios": len(results),
        "results": results
    }
    
    # Sample 2: Database Log Entries
    sample_2 = {
        "sample_type": "database_log_entries",
        "description": "Raw database log entries with timestamps and layer IDs",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_logs": len(logs),
        "logs": logs[:5] if logs else []
    }
    
    # Sample 3: Validation Summary
    sample_3 = {
        "sample_type": "validation_summary",
        "description": "Summary of all validation processes",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "total_decisions": len(results),
            "approved_decisions": len([r for r in results.values() if r.get("final_status") == "approved"]),
            "flagged_decisions": len([r for r in results.values() if r.get("final_status") == "flagged"]),
            "rejected_decisions": len([r for r in results.values() if r.get("final_status") == "rejected"]),
            "average_confidence_score": sum([r.get("validation", {}).get("confidence_score", 0) for r in results.values()]) / len(results) if results else 0,
            "average_bias_score": sum([r.get("bias_detection", {}).get("bias_score", 0) for r in results.values()]) / len(results) if results else 0,
            "average_compliance_score": sum([r.get("legality", {}).get("compliance_score", 0) for r in results.values()]) / len(results) if results else 0
        }
    }
    
    return [sample_1, sample_2, sample_3]

if __name__ == "__main__":
    results, logs, json_samples = run_demo()
    
    print(f"\n📊 DEMO SUMMARY")
    print("=" * 30)
    print(f"✅ Scenarios Tested: {len(results)}")
    print(f"📈 Logs Generated: {len(logs)}")
    print(f"💾 JSON Samples: {len(json_samples)}")
    
    # Print sample JSON output
    print(f"\n📄 SAMPLE JSON OUTPUT:")
    print("=" * 30)
    print(json.dumps(json_samples[0], indent=2, default=str)[:500] + "...")
