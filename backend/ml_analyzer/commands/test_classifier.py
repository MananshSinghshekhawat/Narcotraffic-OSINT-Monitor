from django.core.management.base import BaseCommand
from ml_analyzer.content_classifier import MultimodalFusionModel

class Command(BaseCommand):
    help = 'Test the content classification system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--text',
            type=str,
            help='Text content to classify',
            default='Just got my new supply, best quality pills available. DM for prices. Shipping worldwide.'
        )

    def handle(self, *args, **options):
        self.stdout.write('Testing Content Classification System...')
        
        classifier = MultimodalFusionModel()
        text = options['text']
        
        result = classifier.classify(text=text)
        
        self.stdout.write(
            self.style.SUCCESS(f"Text: {text[:50]}...")
        )
        self.stdout.write(
            f"Combined Risk Score: {result['combined_risk_score']:.3f}"
        )
        self.stdout.write(
            f"Risk Level: {result['risk_level'].upper()}"
        )
        self.stdout.write(
            f"Confidence: {result['confidence']:.3f}"
        )
        
        if result['text_analysis']:
            self.stdout.write(
                f"Text Analysis - Keyword: {result['text_analysis']['keyword_score']:.3f}, "
                f"Phrase: {result['text_analysis']['phrase_score']:.3f}, "
                f"Context: {result['text_analysis']['context_score']:.3f}"
            )
        
        self.stdout.write(
            self.style.SUCCESS("Test completed successfully!")
        )