def urljoin(*parts):
    """TODO: Implement this function"""
    if not parts:
        return ''
    
    # Process first part separately to preserve protocol (e.g., http://)
    first = parts[0].rstrip('/') if parts[0] != '/' else ''
    result = [first]
    
    for part in parts[1:]:
        part = part.strip('/')
        if part:  # skip empty parts
            result.append(part)
    
    # Handle case where first part ends with : (like http:)
    if len(result) > 1 and result[0].endswith(':'):
        return '/'.join(result).replace(':/', '://', 1)
    return '/'.join(result)
