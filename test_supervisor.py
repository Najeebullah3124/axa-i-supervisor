"""
AXA I Supervisor Test Script
Demonstrates the core functionality with sample data and JSON log outputs
"""

import json
import sys
import os
from datetime import datetime, timezone
from axa_supervisor import AXAISupervisor, DecisionStatus

def create_sample_data():
    """Create sample data for testing the supervisor"""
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
        },
        "investment_recommendation": {
            "user_id": "user_11111",
            "decision_type": "investment_advice",
            "input_data": {
                "client_id": "CLT_555",
                "investment_amount": 100000,
                "risk_tolerance": "moderate",
                "investment_horizon": "10_years",
                "age": 45,
                "income": 120000,
                "existing_portfolio": {
                    "stocks": 60,
                    "bonds": 30,
                    "cash": 10
                },
                "investment_goals": "retirement_savings",
                "tax_status": "married_filing_jointly"
            },
            "output_data": {
                "recommended_portfolio": {
                    "stocks": 65,
                    "bonds": 25,
                    "international": 10
                },
                "expected_return": 7.2,
                "risk_score": 6.5,
                "confidence_score": 0.88,
                "recommended_funds": ["VTSAX", "VBTLX", "VTIAX"],
                "rebalancing_schedule": "quarterly"
            }
        }
    }

def test_axa_supervisor():
    """Test the AXA I Supervisor with sample data"""
    print("🚀 Starting AXA I Supervisor Test")
    print("=" * 50)
    
    # Initialize supervisor with layer ID
    supervisor = AXAISupervisor(layer_id="production_layer_1")
    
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
            if validation_result.issues:
                print(f"   ⚠️  Issues: {', '.join(validation_result.issues)}")
            
            # Step 2: Detect Bias
            print("🔍 Step 2: Detecting Bias...")
            bias_result = supervisor.detect_bias(
                scenario_data["input_data"],
                scenario_data["output_data"]
            )
            print(f"   ✅ Bias Detected: {bias_result.has_bias}")
            print(f"   📊 Bias Score: {bias_result.bias_score:.2f}")
            if bias_result.bias_types:
                print(f"   ⚠️  Bias Types: {[bias.value for bias in bias_result.bias_types]}")
            
            # Step 3: Verify Legality
            print("🔍 Step 3: Verifying Legality...")
            legality_result = supervisor.verify_legality(
                scenario_data["output_data"],
                jurisdiction="US"
            )
            print(f"   ✅ Legal: {legality_result.is_legal}")
            print(f"   📊 Compliance Score: {legality_result.compliance_score:.2f}")
            if legality_result.violations:
                print(f"   ⚠️  Violations: {', '.join(legality_result.violations)}")
            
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
            
            # Store results for JSON output
            results[scenario_name] = {
                "decision_id": decision_record.decision_id,
                "user_id": decision_record.user_id,
                "decision_type": decision_record.decision_type,
                "final_status": decision_record.final_status.value,
                "processing_time_ms": decision_record.processing_time_ms,
                "validation": {
                    "is_valid": validation_result.is_valid,
                    "confidence_score": validation_result.confidence_score,
                    "issues": validation_result.issues,
                    "recommendations": validation_result.recommendations
                },
                "bias_detection": {
                    "has_bias": bias_result.has_bias,
                    "bias_score": bias_result.bias_score,
                    "bias_types": [bias.value for bias in bias_result.bias_types],
                    "affected_groups": bias_result.affected_groups,
                    "mitigation_suggestions": bias_result.mitigation_suggestions
                },
                "legality": {
                    "is_legal": legality_result.is_legal,
                    "compliance_score": legality_result.compliance_score,
                    "regulations_checked": legality_result.regulations_checked,
                    "violations": legality_result.violations,
                    "recommendations": legality_result.recommendations
                },
                "timestamp": decision_record.timestamp.isoformat(),
                "layer_id": decision_record.layer_id
            }
            
        except Exception as e:
            print(f"   ❌ Error in {scenario_name}: {str(e)}")
            results[scenario_name] = {"error": str(e)}
    
    # Get decision logs
    print(f"\n📊 Retrieving Decision Logs...")
    logs = supervisor.get_decision_logs()
    print(f"   📈 Total Logs Retrieved: {len(logs)}")
    
    # Close supervisor
    supervisor.close()
    
    return results, logs

def generate_json_samples(results, logs):
    """Generate JSON log samples for delivery"""
    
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
        "logs": logs[:5] if logs else []  # Show first 5 logs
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

def main():
    """Main test function"""
    print("🎯 AXA I Supervisor - Comprehensive Test Suite")
    print("=" * 60)
    
    try:
        # Run the test
        results, logs = test_axa_supervisor()
        
        # Generate JSON samples
        json_samples = generate_json_samples(results, logs)
        
        # Save JSON samples to files
        for i, sample in enumerate(json_samples, 1):
            filename = f"axa_supervisor_sample_{i}.json"
            with open(filename, 'w') as f:
                json.dump(sample, f, indent=2, default=str)
            print(f"💾 Saved JSON sample: {filename}")
        
        # Print summary
        print(f"\n📊 TEST SUMMARY")
        print("=" * 30)
        print(f"✅ Scenarios Tested: {len(results)}")
        print(f"📈 Database Logs: {len(logs)}")
        print(f"💾 JSON Samples Generated: {len(json_samples)}")
        
        # Print sample JSON output
        print(f"\n📄 SAMPLE JSON OUTPUT:")
        print("=" * 30)
        print(json.dumps(json_samples[0], indent=2, default=str)[:500] + "...")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
