#!/usr/bin/env python3
"""
Mobile Tailor AI Services - Server Startup Script

This script provides a convenient way to start the AI services server
with various configuration options.
"""

import os
import sys
import argparse
from api_server import app

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='Mobile Tailor AI Services Server')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to (default: 0.0.0.0)')
    parser.add_argument('--port', type=int, default=5000, help='Port to listen on (default: 5000)')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    parser.add_argument('--no-cors', action='store_true', help='Disable CORS support')
    parser.add_argument('--workers', type=int, default=1, help='Number of worker processes (for production)')
    
    return parser.parse_args()

def main():
    """Main function to start the server"""
    args = parse_arguments()
    
    # Set environment variables based on arguments
    if args.no_cors:
        os.environ['DISABLE_CORS'] = 'true'
    
    print("Starting Mobile Tailor AI Services Server...")
    print(f"Host: {args.host}")
    print(f"Port: {args.port}")
    print(f"Debug: {args.debug}")
    print(f"CORS: {not args.no_cors}")
    print("-" * 50)
    
    try:
        if args.debug:
            # Development mode with auto-reload
            app.run(
                host=args.host,
                port=args.port,
                debug=True,
                use_reloader=True
            )
        else:
            # Production mode
            from waitress import serve
            print(f"Starting production server with {args.workers} workers...")
            serve(
                app,
                host=args.host,
                port=args.port,
                threads=args.workers
            )
    except KeyboardInterrupt:
        print("\nServer stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
