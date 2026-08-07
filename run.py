#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

if __name__ == '__main__':
    from bot.main import main
    main()