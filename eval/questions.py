
QUESTIONS = [
    {
        'level': 'easy',
        'question': 'How many customers are there?',
        'gold_sql': 'SELECT COUNT(*) FROM Customer'
    },
    {
        'level': 'medium',
        'question': 'Which 5 artists have the most albums?',
        'gold_sql': 'SELECT ar.Name, COUNT(*) AS n FROM Artist ar JOIN Album al ON al.ArtistId = ar.ArtistId GROUP BY ar.ArtistId ORDER BY n DESC LIMIT 5'
    },
    {
        'level': 'hard',
        'question': 'Which customers have spent more than 40 dollars in total?',
        'gold_sql': 'SELECT c.FirstName, c.LastName FROM Customer c JOIN Invoice i ON i.CustomerId = c.CustomerId GROUP BY c.CustomerId HAVING SUM(i.Total) > 40'
    },

    {
        'level': 'easy',
        'question': 'How many artists are in the music library?',
        'gold_sql': 'SELECT COUNT(*) FROM Artist'
    },
    {
        'level': 'easy',
        'question': 'How many albums are there?',
        'gold_sql': 'SELECT COUNT(*) FROM Album'
    },
    {
        'level': 'easy',
        'question': 'How many tracks are available?',
        'gold_sql': 'SELECT COUNT(*) FROM Track'
    },
    {
        'level': 'easy',
        'question': 'How many customers are from Brazil?',
        'gold_sql': "SELECT COUNT(*) FROM Customer WHERE Country = 'Brazil'"
    },
    {
        'level': 'easy',
        'question': 'Which 5 tracks are the longest?',
        'gold_sql': 'SELECT Name FROM Track ORDER BY Milliseconds DESC LIMIT 5'
    },
    {
        'level': 'easy',
        'question': 'What is the average price of a track?',
        'gold_sql': 'SELECT AVG(UnitPrice) FROM Track'
    },
    {
        'level': 'easy',
        'question': 'How many invoices are there?',
        'gold_sql': 'SELECT COUNT(*) FROM Invoice'
    },

    {
    'level': 'medium',
    'question': 'Which 5 artists have the most tracks?',
    'gold_sql': '''
        SELECT ar.Name, COUNT(t.TrackId) AS total_tracks
        FROM Artist ar
        JOIN Album al ON al.ArtistId = ar.ArtistId
        JOIN Track t ON t.AlbumId = al.AlbumId
        GROUP BY ar.ArtistId, ar.Name
        ORDER BY total_tracks DESC, ar.Name ASC
        LIMIT 5
    '''
    },
    {
        'level': 'medium',
        'question': 'How many albums does each artist have?',
        'gold_sql': 'SELECT ar.Name, COUNT(al.AlbumId) AS n FROM Artist ar JOIN Album al ON al.ArtistId = ar.ArtistId GROUP BY ar.ArtistId ORDER BY n DESC'
    },
    {
        'level': 'medium',
        'question': 'How many tracks are in each album?',
        'gold_sql': 'SELECT al.Title, COUNT(t.TrackId) AS n FROM Album al JOIN Track t ON t.AlbumId = al.AlbumId GROUP BY al.AlbumId ORDER BY n DESC'
    },
    {
        'level': 'medium',
        'question': 'Which 5 countries have the most customers?',
        'gold_sql': 'SELECT Country, COUNT(*) AS n FROM Customer GROUP BY Country ORDER BY n DESC LIMIT 5'
    },
    {
        'level': 'medium',
        'question': 'What is the total sales amount for each country?',
        'gold_sql': 'SELECT BillingCountry, SUM(Total) AS sales FROM Invoice GROUP BY BillingCountry ORDER BY sales DESC'
    },
    {
        'level': 'medium',
        'question': 'Which 5 genres have the most tracks?',
        'gold_sql': 'SELECT g.Name, COUNT(t.TrackId) AS n FROM Genre g JOIN Track t ON t.GenreId = g.GenreId GROUP BY g.GenreId ORDER BY n DESC LIMIT 5'
    },
    {
        'level': 'medium',
        'question': 'What is the average track price in each genre?',
        'gold_sql': 'SELECT g.Name, AVG(t.UnitPrice) AS avg_price FROM Genre g JOIN Track t ON t.GenreId = g.GenreId GROUP BY g.GenreId ORDER BY avg_price DESC'
    },
    {
        'level': 'medium',
        'question': 'Which 5 employees support the most customers?',
        'gold_sql': 'SELECT e.FirstName, e.LastName, COUNT(c.CustomerId) AS n FROM Employee e JOIN Customer c ON c.SupportRepId = e.EmployeeId GROUP BY e.EmployeeId ORDER BY n DESC LIMIT 5'
    },
    {
        'level': 'medium',
        'question': 'How many invoices does each customer have?',
        'gold_sql': 'SELECT c.FirstName, c.LastName, COUNT(i.InvoiceId) AS n FROM Customer c JOIN Invoice i ON i.CustomerId = c.CustomerId GROUP BY c.CustomerId ORDER BY n DESC'
    },
    {
        'level': 'medium',
        'question': 'Which 5 playlists contain the most tracks?',
        'gold_sql': 'SELECT p.Name, COUNT(pt.TrackId) AS n FROM Playlist p JOIN PlaylistTrack pt ON pt.PlaylistId = p.PlaylistId GROUP BY p.PlaylistId ORDER BY n DESC LIMIT 5'
    },
    {
        'level': 'medium',
        'question': 'What is the total quantity of tracks sold?',
        'gold_sql': 'SELECT SUM(Quantity) FROM InvoiceLine'
    },
    {
        'level': 'medium',
        'question': 'What is the total revenue from each genre?',
        'gold_sql': 'SELECT g.Name, SUM(il.UnitPrice * il.Quantity) AS revenue FROM Genre g JOIN Track t ON t.GenreId = g.GenreId JOIN InvoiceLine il ON il.TrackId = t.TrackId GROUP BY g.GenreId ORDER BY revenue DESC'
    },

    {
    'level': 'hard',
    'question': 'Which invoices have a total greater than 10 dollars?',
    'gold_sql': 'SELECT InvoiceId, Total FROM Invoice WHERE Total > 10'
    },

    {
        'level': 'hard',
        'question': 'Which customers have never made a purchase?',
        'gold_sql': 'SELECT c.FirstName, c.LastName FROM Customer c LEFT JOIN Invoice i ON i.CustomerId = c.CustomerId WHERE i.InvoiceId IS NULL'
    },
    {
    'level': 'hard',
    'question': 'Which artists have an average track duration longer than 5 minutes in genres other than TV Shows, Sci Fi & Fantasy, and Science Fiction?',
    'gold_sql': '''
        SELECT ar.Name,
               AVG(t.Milliseconds) / 60000.0 AS avg_minutes
        FROM Artist ar
        JOIN Album al ON al.ArtistId = ar.ArtistId
        JOIN Track t ON t.AlbumId = al.AlbumId
        JOIN Genre g ON g.GenreId = t.GenreId
        WHERE g.Name NOT IN (
            'TV Shows',
            'Sci Fi & Fantasy',
            'Science Fiction'
        )
        GROUP BY ar.ArtistId
        HAVING AVG(t.Milliseconds) > 300000
    '''
    },
    {
        'level': 'hard',
        'question': 'Which customers have spent more than the average amount spent by all customers?',
        'gold_sql': 'SELECT c.FirstName, c.LastName, SUM(i.Total) AS spending FROM Customer c JOIN Invoice i ON i.CustomerId = c.CustomerId GROUP BY c.CustomerId HAVING SUM(i.Total) > (SELECT AVG(total_spent) FROM (SELECT SUM(Total) AS total_spent FROM Invoice GROUP BY CustomerId))'
    },
    {
        'level': 'hard',
        'question': 'Which tracks have never been purchased?',
        'gold_sql': 'SELECT t.Name FROM Track t LEFT JOIN InvoiceLine il ON il.TrackId = t.TrackId WHERE il.InvoiceLineId IS NULL'
    },
    {
        'level': 'hard',
        'question': 'Which genres have generated more than 100 dollars in sales?',
        'gold_sql': 'SELECT g.Name, SUM(il.UnitPrice * il.Quantity) AS revenue FROM Genre g JOIN Track t ON t.GenreId = g.GenreId JOIN InvoiceLine il ON il.TrackId = t.TrackId GROUP BY g.GenreId HAVING SUM(il.UnitPrice * il.Quantity) > 100'
    },
    {
        'level': 'hard',
        'question': 'Which customers purchased music from more than 5 different genres?',
        'gold_sql': 'SELECT c.FirstName, c.LastName, COUNT(DISTINCT t.GenreId) AS genre_count FROM Customer c JOIN Invoice i ON i.CustomerId = c.CustomerId JOIN InvoiceLine il ON il.InvoiceId = i.InvoiceId JOIN Track t ON t.TrackId = il.TrackId GROUP BY c.CustomerId HAVING COUNT(DISTINCT t.GenreId) > 5'
    },

    {
        'level': 'easy',
        'question': 'What is the cheapest track price?',
        'gold_sql': 'SELECT MIN(UnitPrice) FROM Track'
    },


]
