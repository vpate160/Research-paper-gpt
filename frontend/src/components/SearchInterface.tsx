import React, { useState } from 'react';
import styled from 'styled-components';

const SearchContainer = styled.div`
  background: transparent;
`;

const SearchForm = styled.form`
  display: flex;
  flex-direction: column;
  gap: 12px;
`;

const SearchInput = styled.textarea`
  padding: 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 14px;
  resize: vertical;
  min-height: 80px;
  font-family: inherit;

  &:focus {
    outline: none;
    border-color: #2563eb;
  }

  &::placeholder {
    color: #9ca3af;
  }
`;

const SearchButton = styled.button<{ loading?: boolean }>`
  background: #2563eb;
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: ${props => props.loading ? 'not-allowed' : 'pointer'};
  opacity: ${props => props.loading ? 0.7 : 1};

  &:hover:not(:disabled) {
    background: #1d4ed8;
  }

  &:disabled {
    cursor: not-allowed;
  }
`;

const ExampleQueries = styled.div`
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #e5e7eb;
`;

const ExampleTitle = styled.h4`
  color: #6b7280;
  margin-bottom: 8px;
  font-size: 0.9rem;
  font-weight: 500;
`;

const ExampleQuery = styled.button`
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
  padding: 6px 12px;
  margin: 4px 4px 4px 0;
  font-size: 0.8rem;
  color: #374151;
  cursor: pointer;

  &:hover {
    background: #f3f4f6;
  }
`;

interface SearchInterfaceProps {
  onSearch: (query: string) => void;
  loading: boolean;
}

const SearchInterface: React.FC<SearchInterfaceProps> = ({ onSearch, loading }) => {
  const [query, setQuery] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onSearch(query.trim());
    }
  };

  const exampleQueries = [
    "microgravity effects on bone density",
    "stem cells in space environment",
    "space biology and physiological adaptation", 
    "neural development in microgravity",
    "spaceflight genomics and gene expression"
  ];

  const handleExampleClick = (example: string) => {
    setQuery(example);
    onSearch(example);
  };

  return (
    <SearchContainer>
      <SearchForm onSubmit={handleSubmit}>
        <SearchInput
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter a research topic, abstract, or specific paper you're interested in..."
          disabled={loading}
        />
        
        <SearchButton 
          type="submit" 
          disabled={loading || !query.trim()}
          loading={loading}
        >
          {loading ? '🔍 Searching...' : '🚀 Find Similar Papers'}
        </SearchButton>
      </SearchForm>

      <ExampleQueries>
        <ExampleTitle>💡 Try these examples:</ExampleTitle>
        {exampleQueries.map((example, index) => (
          <ExampleQuery
            key={index}
            onClick={() => handleExampleClick(example)}
            disabled={loading}
          >
            {example}
          </ExampleQuery>
        ))}
      </ExampleQueries>
    </SearchContainer>
  );
};

export default SearchInterface;
