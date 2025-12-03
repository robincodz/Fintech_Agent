"""
Fintech Intelligence Agent - Terminal Interface

This module provides a command-line interface for the Fintech Intelligence Agent.
Users can submit natural language queries about financial regulations, and the
system will orchestrate multiple agents to gather intelligence and deliver reports.

Requirements: 11.1, 11.2, 11.3, 11.5
"""

import os
import sys
from dotenv import load_dotenv
from workflow import run_workflow

# Load environment variables
load_dotenv()


def display_welcome():
    """
    Display welcome message and instructions on startup.
    
    Requirements: 11.1
    """
    print("\n" + "=" * 70)
    print("  FINTECH INTELLIGENCE AGENT")
    print("=" * 70)
    print("\nWelcome to the Fintech Intelligence Agent!")
    print("\nThis system helps you gather intelligence on:")
    print("  • Financial regulations and compliance updates")
    print("  • Cryptocurrency and blockchain legislation")
    print("  • AI/ML regulations in finance")
    print("  • Banking and payment system laws")
    print("  • Cross-border regulatory changes")
    print("\nSimply enter your query, and the system will:")
    print("  1. Search authoritative sources")
    print("  2. Extract and analyze relevant information")
    print("  3. Generate a comprehensive intelligence report")
    print("  4. Deliver the report to your email")
    print("\nType 'quit' or 'exit' to terminate the program.")
    print("=" * 70 + "\n")


def display_processing():
    """
    Display processing message when query is submitted.
    
    Requirements: 11.2
    """
    print("\n🔄 Processing your query...")
    print("   This may take 50-80 seconds as we:")
    print("   • Parse your query")
    print("   • Execute targeted searches")
    print("   • Extract content from sources")
    print("   • Analyze intelligence")
    print("   • Generate comprehensive report")
    print("   • Deliver via email")
    print("\n   Please wait...\n")


def display_completion(state: dict):
    """
    Display completion message with confidence score and recipient email.
    
    Requirements: 11.3, 11.4
    
    Args:
        state: Final workflow state containing results and metadata
    """
    print("\n" + "=" * 70)
    print("  WORKFLOW COMPLETE")
    print("=" * 70)
    
    # Display confidence score
    confidence_score = state.get('confidence_score', 0.0)
    print(f"\n✓ Confidence Score: {confidence_score:.2f}")
    
    # Display recipient email
    recipient_email = os.getenv('RECIPIENT_EMAIL', 'Not configured')
    email_sent = state.get('email_sent', False)
    
    if email_sent:
        print(f"✓ Report delivered to: {recipient_email}")
    else:
        print(f"✗ Email delivery failed. Check logs for details.")
        print(f"  Intended recipient: {recipient_email}")
    
    # Display human review warning if needed
    needs_human_review = state.get('needs_human_review', False)
    if needs_human_review:
        print("\n⚠️  WARNING: Human review required!")
        print("   This report requires manual verification due to:")
        
        # Check why human review is needed
        if confidence_score < 0.7:
            print(f"   • Low confidence score ({confidence_score:.2f} < 0.7)")
        
        critical_alerts = state.get('critical_alerts', [])
        if len(critical_alerts) > 0:
            print(f"   • Critical alerts present ({len(critical_alerts)} alert(s))")
        
        issues_found = state.get('issues_found', [])
        if len(issues_found) > 0:
            print(f"   • Issues detected during fact-checking:")
            for issue in issues_found[:3]:  # Show first 3 issues
                print(f"     - {issue}")
            if len(issues_found) > 3:
                print(f"     ... and {len(issues_found) - 3} more issue(s)")
    
    # Display summary statistics
    print("\n📊 Summary:")
    print(f"   • Category: {state.get('category', 'Unknown')}")
    print(f"   • Jurisdictions: {', '.join(state.get('jurisdictions', ['None']))}")
    print(f"   • Sources analyzed: {len(state.get('extracted_intel', []))}")
    print(f"   • Critical alerts: {len(state.get('critical_alerts', []))}")
    print(f"   • Action items: {len(state.get('action_items', []))}")
    
    # Display errors if any
    errors = state.get('errors', [])
    if len(errors) > 0:
        print(f"\n⚠️  {len(errors)} error(s) occurred during processing:")
        for error in errors[:3]:  # Show first 3 errors
            print(f"   • {error}")
        if len(errors) > 3:
            print(f"   ... and {len(errors) - 3} more error(s)")
    
    print("\n" + "=" * 70 + "\n")


def get_user_query() -> str:
    """
    Prompt user for query input.
    
    Returns:
        User's query string, or empty string if user wants to quit
        
    Requirements: 11.2, 11.5
    """
    try:
        query = input("Enter your query (or 'quit' to exit): ").strip()
        return query
    except (KeyboardInterrupt, EOFError):
        # Handle Ctrl+C or Ctrl+D gracefully
        print("\n\nExiting...")
        return "quit"


def main():
    """
    Main entry point for the terminal interface.
    
    Displays welcome message, enters query loop, processes queries,
    and displays results. Handles quit command for graceful termination.
    
    Requirements: 11.1, 11.2, 11.3, 11.5
    """
    # Display welcome message
    display_welcome()
    
    # Main query loop
    while True:
        # Get user query
        query = get_user_query()
        
        # Check for quit command
        if query.lower() in ['quit', 'exit', 'q']:
            print("\nThank you for using the Fintech Intelligence Agent!")
            print("Goodbye! 👋\n")
            sys.exit(0)
        
        # Skip empty queries
        if not query:
            print("⚠️  Please enter a valid query.\n")
            continue
        
        # Display processing message
        display_processing()
        
        try:
            # Run the workflow
            final_state = run_workflow(query)
            
            # Display completion message
            display_completion(final_state)
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Query processing interrupted by user.")
            print("Returning to query prompt...\n")
            continue
            
        except Exception as e:
            print("\n" + "=" * 70)
            print("  ERROR")
            print("=" * 70)
            print(f"\n❌ An error occurred while processing your query:")
            print(f"   {type(e).__name__}: {str(e)}")
            print("\nPlease try again with a different query.")
            print("If the problem persists, check your API configuration.")
            print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
