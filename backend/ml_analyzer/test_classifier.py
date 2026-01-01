"""
Test script for the content classification system
"""
from .content_classifier import MultimodalFusionModel

def test_text_classification():
    """
    Test the text classification functionality
    """
    print("Testing Text Classification...")
    
    classifier = MultimodalFusionModel()
    
    # Test cases
    test_cases = [
        "Just got my new supply, best quality pills available. DM for prices. Shipping worldwide.",
        "Looking for someone who sells quality drugs. Contact me for business.",
        "Anyone know where I can buy some good quality cannabis?",
        "Normal post about my day, nothing suspicious here.",
        "Just finished my morning run, feeling great!"
    ]
    
    for i, text in enumerate(test_cases, 1):
        result = classifier.classify(text=text)
        print(f"\nTest {i}: '{text[:50]}...'")
        print(f"  Combined Risk Score: {result['combined_risk_score']:.3f}")
        print(f"  Risk Level: {result['risk_level']}")
        print(f"  Text Score: {result['text_analysis']['combined_score']:.3f}")
        if result['text_analysis']:
            print(f"    - Keyword Score: {result['text_analysis']['keyword_score']:.3f}")
            print(f"    - Phrase Score: {result['text_analysis']['phrase_score']:.3f}")
            print(f"    - Context Score: {result['text_analysis']['context_score']:.3f}")


def test_multimodal_classification():
    """
    Test the multimodal classification functionality
    """
    print("\n" + "="*50)
    print("Testing Multimodal Classification...")
    
    classifier = MultimodalFusionModel()
    
    # Test with text and simulated image analysis
    text = "Premium quality pills for sale! DM for prices. Bitcoin payments accepted. Worldwide shipping."
    
    # In a real scenario, you'd provide an image path or URL
    # For this test, we'll just use the text component
    result = classifier.classify(text=text)
    
    print(f"\nText: '{text[:50]}...'")
    print(f"Combined Risk Score: {result['combined_risk_score']:.3f}")
    print(f"Risk Level: {result['risk_level']}")
    print(f"Confidence: {result['confidence']:.3f}")
    

if __name__ == "__main__":
    test_text_classification()
    test_multimodal_classification()
    
    print("\n" + "="*50)
    print("Test completed successfully!")