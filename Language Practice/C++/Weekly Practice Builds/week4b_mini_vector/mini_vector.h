#ifndef MINI_VECTOR_H
#define MINI_VECTOR_H

// Size is how many values are stored. Capacity is how many would fit before
// it has to allocate a bigger array.
class MiniVector
{
public:
    MiniVector() = default;
    ~MiniVector();

    // Deep copies: the new object gets its own array (lesson 21.13).
    MiniVector(const MiniVector& other);
    MiniVector& operator=(const MiniVector& other);

    // PART 2 TODO: declare the move constructor and move assignment here.
    //              Mark them noexcept.

    // Adds a value to the end, growing the array if it is full.
    void pushBack(int value);

    int getSize() const;
    int getCapacity() const;

    // Think about it: why are there two versions?
    int& operator[](int index);
    const int& operator[](int index) const;

private:
    int* m_data{ nullptr };
    int m_size{ 0 };
    int m_capacity{ 0 };
};

#endif
