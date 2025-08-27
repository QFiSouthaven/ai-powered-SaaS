# Mock aiofiles module for testing
import asyncio

class MockAsyncFile:
    def __init__(self, content=""):
        self.content = content
        
    async def read(self):
        return self.content
        
    async def write(self, data):
        self.content += data
        
    async def __aenter__(self):
        return self
        
    async def __aexit__(self, *args):
        pass

def open(filename, mode='r', encoding='utf-8'):
    return MockAsyncFile()