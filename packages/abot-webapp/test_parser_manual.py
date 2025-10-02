import sys; sys.path.append('.')
import pandas as pd
from pathlib import Path
from abot_webapp.engine.parser import FileParser

def create_test_excel():
    """Create a simple test Excel file"""
    data = {
        'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
        'Region': ['East', 'West', 'East'],
        'Revenue': [5000, 4200, 6000],
        'Margin': ['25%', '18%', '26%']
    }
    df = pd.DataFrame(data)
    test_file = Path("test_data.xlsx")
    df.to_excel(test_file, index=False)
    print(f"Created test file: {test_file}")
    return test_file

def test_parser():
    """Test the FileParser"""
    # Create test file
    test_file = create_test_excel()
    
    try:
        # Test the parser
        parser = FileParser()
        result = parser.parse_file(test_file)
        
        print("✅ Parser test successful!")
        print(f"Parsed {len(result['dataframe'])} rows, {len(result['dataframe'].columns)} columns")
        print(f"Columns: {list(result['dataframe'].columns)}")
        print("\nFirst few rows:")
        print(result['dataframe'].head())
        
    except Exception as e:
        print(f"❌ Parser test failed: {e}")
        
    finally:
        # Clean up
        if test_file.exists():
            test_file.unlink()
            print(f"Cleaned up {test_file}")

if __name__ == "__main__":
    test_parser()
